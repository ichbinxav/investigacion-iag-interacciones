import typst
try:typst.compile('Interacciones_IX.typ',output='Interacciones_IX.pdf')
except Exception as e: print(e,getattr(e,'diagnostic','')[:1200]);raise
