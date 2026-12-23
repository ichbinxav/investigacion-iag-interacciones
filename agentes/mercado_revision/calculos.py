"""Cuentas del informe. Entradas publicas; lo marcado SUPUESTO es mio."""
import json
r={}
u=63600+34100+17200+7500
r["valladolid_unidades"]=u
r["valladolid_eur_unidad_media"]=368213/u
r["valladolid_eur_unidad_si_solo_altas_techo"]=368213/63600
r["valladolid_eur_ano"]=368213/2
# Moncloa lote cooficiales
r["moncloa_baja_recalculada"]=1-286978.40/614264
r["moncloa_eur_palabra_estimado"]=0.064*(1-0.53281)
r["moncloa_eur_palabra_por_volumen"]=286978.40/9.59e6
# AWS A2I ejemplo 3
t=100000*.03+100000*.02+200000*3*.012
r["a2i_ejemplo3_total"]=t; r["a2i_ejemplo3_por_pagina"]=t/200000
# Rev
r["rev_humano_entre_ia"]=1.99/.25; r["rev_humano_usd_hora_audio"]=1.99*60
# Congreso
r["congreso_castellano_eur_hora"]=1.65*60; r["congreso_cooficiales_eur_hora"]=2.85*60
# Prolific: coste por hora con comision, a paga recomendada y minima
r["prolific_usd_hora_recomendada"]=12*1.428; r["prolific_usd_hora_minima"]=8*1.428
r["12oct_baja"]=1-57138/82320; r["alcorcon_baja"]=1-22000/34900
# SUPUESTO: ingreso anual posible = gasto*fraccion_evitable*parte cobrada
r["SUPUESTO_ingreso_anual_por_contrato"]={n:{f"ahorro{int(a*100)}_cobro{int(c*100)}":round(g*a*c)
  for a in(.1,.3,.5) for c in(.2,)} for n,g in
  {"Valladolid":368213/2,"PuertaDeHierro":548133/2,"PrincipeAsturias":126849.16,"12Octubre":57138,"Alcorcon":22000,"Moncloa_cooficiales":286978.40}.items()}
json.dump(r,open("calculos.json","w"),indent=1,ensure_ascii=False);print(json.dumps(r,indent=1,ensure_ascii=False))
