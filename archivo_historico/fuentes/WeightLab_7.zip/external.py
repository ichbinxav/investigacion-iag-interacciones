from inference import *
m=Candidate();X=np.load('ext.npy')
r=np.vstack([m.predict(a[:,:-1]) for a in np.array_split(X,4)]);loss=-r[np.arange(len(X)),X[:,-1]]
print(len(X),np.exp(loss.mean()),(r.argmax(1)==X[:,-1]).sum(),flush=True)
np.save('external_loss',loss)
