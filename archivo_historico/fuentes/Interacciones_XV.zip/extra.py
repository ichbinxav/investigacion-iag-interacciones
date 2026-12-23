import duckdb,os,time,sys
con=duckdb.connect(config={'threads':1,'memory_limit':'100MB'})
for k in range(11,13):
 path='%02d.parquet'%k
 if not os.path.isfile(path):continue
 if os.path.isfile(path+'.csv') and os.path.getsize(path+'.csv')>20: continue
 con.execute(f"""copy (select floor(fare_amount+coalesce(extra,0)+tip_amount+tolls_amount)::bigint s,least(100,floor(trip_distance))::int dist,(total_amount>=75)::int y,count(*) n from '{path}' where total_amount is not null and fare_amount is not null and tip_amount is not null and tolls_amount is not null and trip_distance is not null group by all order by 1,2,3) to '{path}.csv' (header)""")
 print(path,con.execute(f"select sum(n),sum(y*n),min(s) filter(where y=1) from '{path}.csv'").fetchall(),flush=True)
