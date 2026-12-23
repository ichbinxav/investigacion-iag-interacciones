import typst
try:typst.compile('Interacciones_X.typ',output='Interacciones_X.pdf')
except Exception as e: print(e,getattr(e,'diagnostic','')[:1200]);raise
