import typst
try:typst.compile('Interacciones_XI.typ',output='Interacciones_XI.pdf')
except Exception as e: print(e,getattr(e,'diagnostic','')[:1200]);raise
