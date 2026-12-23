"""Ejecuta run_model.py (o una version corregida) entero en CPU con el modelo mini.
Solo cambia el dispositivo y el tokenizador; la logica de cuantizacion es la del archivo indicado.
uso: arnes.py ARCHIVO_RUN_MODEL SALIDA BITS MASCARA ETAPA MODELO [--pack] [--reference]"""
import sys,types,torch,numpy as np
from pathlib import Path
src,out,bits,mask,stage,modelo=sys.argv[1:7];extra=sys.argv[7:]
t=Path(src).read_text()
def cambia(a,b,n=None):
 global t
 assert a in t,a
 t=t.replace(a,b)
cambia('assert torch.cuda.is_available();','');cambia(",device_map={'':'cuda:0'}",'');cambia("device='cuda'","device='cpu'");cambia('.cuda()','.cpu()');cambia(".to('cuda')",".to('cpu')");cambia('torch.cuda.synchronize();','');cambia('torch.cuda.max_memory_allocated()','0')
# la evaluacion usa aritmetica FP32 sobre los mismos pesos BF16 (BF16 en esta CPU es muy lento)
cambia('Ts=[.85','m.float();Ts=[.85')
cambia('from transformers import AutoModelForCausalLM,AutoTokenizer','from transformers import AutoModelForCausalLM')
class Tok:
 @staticmethod
 def from_pretrained(*a,**k):return lambda s,**k:{'input_ids':list(s.encode('latin1'))}
torch.set_num_threads(1)
sys.path.insert(0,str(Path(src).resolve().parent))
T=Path(__file__).resolve().parent
sys.argv=['run_model.py','--model',modelo,'--data',str(T/'mini/data'),'--out',out,'--bits',bits,'--mask',mask,'--stage',stage]+extra
if '--guarda' in sys.argv:
 sys.argv.remove('--guarda');cambia('m.float();Ts=',"torch.save({k:v.clone() for k,v in m.state_dict().items()},out/'reconstruido.pt');m.float();Ts=")
g={'__name__':'__main__','__file__':src,'AutoTokenizer':Tok};t=t.replace('print(encoded,flush=True)','print(res["mask"],res["target_bits"],res["effective_bits"],"nll",round(float(np.mean(res["raw_window_nll"])),5),"ppl",round(res["ppl"],4),"T",res["temperature"],flush=True)')
exec(compile(t,src,'exec'),g)
