import pycdlib,sys,hashlib
def ls(p):
    i=pycdlib.PyCdlib();i.open(p);out={}
    f=open(p,'rb')
    for d,ds,fs in i.walk(iso_path='/'):
        for n in fs:
            q=d.rstrip('/')+'/'+n;r=i.get_record(iso_path=q)
            f.seek(r.extent_location()*2048);out[q]=(r.extent_location(),r.get_data_length())
    return out
