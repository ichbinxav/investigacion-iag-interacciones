import os
import re
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import numpy as np

CHUNK = 64 * 1024**2
TYPES = {"BF16": "<u2", "F16": "<f2", "I32": "<i4", "F32": "<f4"}

class ModelRanges:
    def __init__(self, variant):
        self.variant = variant
        self.root = Path(os.environ.get("WL27_CACHE", ".")) / variant
        self.root.mkdir(exist_ok=True)
        suffix = '' if variant == 'BF16' else '-' + variant
        self.url = f'https://huggingface.co/Qwen/Qwen2.5-7B-Instruct{suffix}/resolve/main/'
        self.fetch("model.safetensors.index.json", self.root / "index.json")
        index = json.loads((self.root / "index.json").read_text())
        self.entries = {}
        for shard in sorted(set(index["weight_map"].values())):
            path = self.root / (shard + ".header")
            self.fetch(shard, path, (0, 262144))
            with path.open('rb') as f:
                size = int.from_bytes(f.read(8), 'little')
                metadata = json.loads(f.read(size))
            for key, value in metadata.items():
                if key == '__metadata__':
                    continue
                start, stop = value['data_offsets']
                self.entries[key] = (shard, start + size + 8, stop + size + 8, value['shape'], value['dtype'])
        assert set(index["weight_map"]) == set(self.entries)

    def fetch(self, remote, path, interval=None):
        if path.exists():
            return
        temporary = path.with_suffix(path.suffix + '.partial')
        cmd = ['curl', '-fsSL', '--retry', '3', '--max-time', '150']
        if interval:
            start, end = interval
            cmd += ['-r', f'{start}-{end-1}', '--max-filesize', str(end-start), '-D', str(temporary)+'.headers']
        subprocess.run(cmd+[self.url+remote,'-o',str(temporary)],check=True)
        if interval:
            headers = Path(str(temporary)+'.headers')
            assert re.search(fr'content-range: bytes {start}-{end-1}/\d+',headers.read_text(),re.I)
            headers.unlink()
            assert temporary.stat().st_size == end-start
        os.replace(temporary,path)

    def chunks(self, keys, max_chunk=CHUNK):
        segments = []
        for shard,start,stop,*_ in sorted(self.entries[key] for key in keys):
            if segments and segments[-1][0] == shard and segments[-1][2] == start:
                segments[-1] = (shard,segments[-1][1],stop)
            else:
                segments.append((shard,start,stop))
        return [(shard,a,min(a+max_chunk,stop)) for shard,start,stop in segments for a in range(start,stop,max_chunk)]

    def path(self, job):
        return self.root / ('%s-%d-%d' % job)

    def download(self, jobs):
        def receive(job):
            shard,start,end = job
            self.fetch(shard,self.path(job),(start,end))
        with ThreadPoolExecutor(5) as pool:
            list(pool.map(receive,jobs))

    def tensor(self,key,jobs):
        shard,start,end,shape,dtype = self.entries[key]
        buf = bytearray()
        for job in jobs:
            s,a,b = job
            if s==shard and a<end and b>start:
                with self.path(job).open('rb') as f:
                    f.seek(max(a,start)-a)
                    buf.extend(f.read(min(b,end)-max(a,start)))
        assert len(buf)==end-start
        return np.frombuffer(buf,TYPES[dtype]).reshape(shape)

    def as_float(self, key, values):
        if self.entries[key][-1] == "BF16":
            return (values.astype('u4') << 16).view('f4')
        return values.astype('f4')

    def matrices(self,key,rows=2048):
        shard,start,end,shape,dtype=self.entries[key]
        row_bytes=shape[1]*np.dtype(TYPES[dtype]).itemsize
        jobs=self.chunks([key],rows*row_bytes*4)
        with ThreadPoolExecutor(4) as executor:
            def receive(job):
                self.fetch(job[0],self.path(job),job[1:])
            futures={}
            for i,job in enumerate(jobs):
                for j in range(i,min(i+4,len(jobs))):
                    if j not in futures:
                        futures[j]=executor.submit(receive,jobs[j])
                futures[i].result()
                raw=self.path(job).read_bytes()
                self.path(job).unlink()
                for offset in range(0,len(raw),rows*row_bytes):
                    data=np.frombuffer(raw[offset:offset+rows*row_bytes],TYPES[dtype]).reshape(-1,shape[1])
                    yield (job[1]-start+offset)//row_bytes,self.as_float(key,data)
