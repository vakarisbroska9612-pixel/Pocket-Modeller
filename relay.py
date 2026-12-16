import asyncio, itertools, os, queue
from mcp.server.fastmcp import FastMCP
from starlette.responses import JSONResponse

KEY=os.environ['KEY']          # long random secret
mcp=FastMCP('phone-modeller', host='0.0.0.0', port=int(os.environ.get('PORT',8000)),
            streamable_http_path=f'/{KEY}/mcp', stateless_http=True)
todo=queue.Queue(); results={}; ids=itertools.count(1)

async def send(**c):
    c['id']=next(ids); todo.put(c)
    for _ in range(150):
        if c['id'] in results: return results.pop(c['id'])
        await asyncio.sleep(.2)
    return 'Phone did not answer. Open the app and tap Connect.'

@mcp.tool()
async def add_object(kind: str='box', size: list[float]|None=None, pos: list[float]|None=None, rot: float=0) -> str:
    """Add a 'box' or 'cylinder'. size=[width,depth,height] and pos=[x,y,z] centre, metres, Z up."""
    return await send(cmd='add',kind=kind,size=size,pos=pos,rot=rot)
@mcp.tool()
async def transform(index: int, pos: list[float]|None=None, size: list[float]|None=None, rot: float|None=None) -> str:
    """Change an object's position, size or Z rotation in degrees."""
    return await send(cmd='transform',index=index,pos=pos,size=size,rot=rot)
@mcp.tool()
async def delete(index: int) -> str:
    """Delete one object."""
    return await send(cmd='delete',index=index)
@mcp.tool()
async def list_scene() -> str:
    """List all objects in order."""
    return await send(cmd='list')
@mcp.tool()
async def export(format: str='fbx') -> str:
    """Save to the phone's Downloads as 'fbx' or 'obj'."""
    return await send(cmd='export',format=format)

@mcp.custom_route(f'/{KEY}/pull', methods=['GET'])
async def pull(req):
    return JSONResponse(None if todo.empty() else todo.get())
@mcp.custom_route(f'/{KEY}/push', methods=['POST'])
async def push(req):
    d=await req.json(); results[d['id']]=d['out']; return JSONResponse(True)

mcp.run(transport='streamable-http')
