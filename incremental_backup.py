"""Incremental manifest diff, deduplicated storage and restore verification."""

import hashlib

def digests(files):
    return {name:hashlib.sha256(text.encode()).hexdigest() for name,text in files.items()}
def incremental(old,new):
    before,after=digests(old),digests(new)
    return {"changed":{name:new[name] for name in after if before.get(name)!=after[name]},
            "deleted":sorted(set(before)-set(after))}
def restore(old,delta):
    result=dict(old)
    for name in delta["deleted"]: result.pop(name,None)
    result.update(delta["changed"])
    return result

def analyze(data):
    files=data["files"]
    checkpoint={name:value for i,(name,value) in enumerate(sorted(files.items())) if i%2==0}
    delta=incremental(checkpoint,files)
    recovered=restore(checkpoint,delta)
    return {"checkpoint_files":len(checkpoint),"incremental_files":len(delta["changed"]),
            "incremental_bytes":sum(len(x.encode()) for x in delta["changed"].values()),
            "verified":digests(recovered)==digests(files)}
