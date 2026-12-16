import json, math, ssl, threading, time, urllib.request
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Mesh, Line
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import platform
import model

class View(Widget):
    def __init__(s, app, **kw):
        super().__init__(**kw); s.app=app; s.yaw=.7; s.pitch=.6; s.zoom=1
        s.bind(size=s.draw, pos=s.draw)
    def proj(s, p):
        x,y,z=p; c,n=math.cos(s.yaw),math.sin(s.yaw); x,y=c*x-n*y, n*x+c*y
        c,n=math.cos(s.pitch),math.sin(s.pitch); k=min(s.size)/6*s.zoom
        return s.center_x+x*k, s.center_y+(z*c+y*n)*k, y*c-z*n
    def draw(s,*a):
        s.canvas.clear(); faces=[]
        for i,o in enumerate(s.app.scene):
            v,f=model.mesh(o); pv=[s.proj(p) for p in v]
            for face in f:
                q=[pv[j] for j in face]
                faces.append((sum(p[2] for p in q)/len(q), i, q))
        with s.canvas:
            Color(.4,.4,.45)
            for t in range(-3,4):
                for a,b in (((t,-3,0),(t,3,0)),((-3,t,0),(3,t,0))):
                    Line(points=[*s.proj(a)[:2],*s.proj(b)[:2]])
            for d,i,q in sorted(faces, key=lambda f:-f[0]):
                g=.75 if i==s.app.sel else .5
                Color(g, g*.8 if i==s.app.sel else g, .3 if i==s.app.sel else g)
                vs=[]
                for p in q: vs+=[p[0],p[1],0,0]
                Mesh(vertices=vs, indices=list(range(len(q))), mode='triangle_fan')
                Color(.1,.1,.1); Line(points=[c for p in q for c in p[:2]], close=True)
    def on_touch_down(s,t):
        if s.collide_point(*t.pos): t.grab(s); return True
    def on_touch_move(s,t):
        if t.grab_current is s:
            s.yaw+=t.dx*.01; s.pitch=max(0,min(1.5,s.pitch-t.dy*.01)); s.draw()

class Modeller(App):
    def build(s):
        s.scene=[]; s.sel=-1; s.url=''
        s.tile_presets={
            'Rectangular paving slab': (600,300,80),
            'Rectangular brick': (200,100,60),
            'Large concrete slab': (900,600,100),
            'Square tile': (300,300,50),
            'Custom box': (600,300,80),
        }
        root=BoxLayout(orientation='vertical'); s.view=View(s)
        s.status=Label(text='Drag to orbit', size_hint_y=.06)
        s.link=TextInput(hint_text='https://your-relay/KEY', multiline=False, size_hint_y=.07)
        s.link.bind(on_text_validate=lambda w: s.connect(w.text))
        root.add_widget(s.link)

        # Tile presets and editable dimensions (millimetres).
        tile_row=BoxLayout(size_hint_y=.105, spacing=2, padding=1)
        s.tile_spinner=Spinner(text='Rectangular paving slab', values=tuple(s.tile_presets),
                               size_hint_x=.39, font_size='13sp')
        def dimension_field(label, value):
            column=BoxLayout(orientation='vertical', size_hint_x=.15, spacing=0)
            column.add_widget(Label(text=label, size_hint_y=.38, font_size='10sp'))
            field=TextInput(text=str(value), multiline=False, input_filter='float',
                            size_hint_y=.62, font_size='14sp')
            column.add_widget(field)
            return column,field
        w_col,s.tile_w=dimension_field('W mm',600)
        d_col,s.tile_d=dimension_field('D mm',300)
        h_col,s.tile_h=dimension_field('H mm',80)
        tile_add=Button(text='Add Tile', size_hint_x=.16, font_size='13sp',
                        on_release=lambda b: s.add_tile())
        s.tile_spinner.bind(text=s.update_tile_dimensions)
        for widget in (s.tile_spinner,w_col,d_col,h_col,tile_add):
            tile_row.add_widget(widget)
        root.add_widget(tile_row)
        root.add_widget(s.view); root.add_widget(s.status)
        rows=[['Box','Cylinder','Next','Delete'],['X-','X+','Y-','Y+'],['Z-','Z+','Rotate','Zoom'],
              ['Wide','Deep','Tall','Smaller'],['Export OBJ','Export FBX','Connect']]
        for r in rows:
            row=BoxLayout(size_hint_y=.075)
            for n in r: row.add_widget(Button(text=n, on_release=lambda b: s.press(b.text)))
            root.add_widget(row)
        return root
    def update_tile_dimensions(s, spinner, value):
        dims=s.tile_presets.get(value)
        if dims:
            s.tile_w.text=str(dims[0]); s.tile_d.text=str(dims[1]); s.tile_h.text=str(dims[2])
    def add_tile(s):
        try:
            dims=[float(field.text) for field in (s.tile_w,s.tile_d,s.tile_h)]
            if any(not math.isfinite(v) or v<=0 or v>10000 for v in dims):
                raise ValueError('Dimensions must be between 0 and 10000 mm')
            s.run_cmd({'cmd':'add','kind':'box',
                       'size':[v/1000.0 for v in dims],
                       'tile_type':s.tile_spinner.text})
        except Exception as e:
            s.status.text=('error: %s'%e)[:60]
    def press(s,n):
        if n in ('Box','Cylinder'): s.run_cmd({'cmd':'add','kind':n.lower()})
        elif n=='Next' and s.scene: s.sel=(s.sel+1)%len(s.scene)
        elif n=='Zoom': s.view.zoom = .5 if s.view.zoom>=2 else s.view.zoom*1.4
        elif n=='Connect': s.connect(s.link.text)
        elif n.startswith('Export'): s.run_cmd({'cmd':'export','format':n[-3:].lower()})
        elif 0<=s.sel<len(s.scene):
            o=s.scene[s.sel]
            if n=='Delete': s.run_cmd({'cmd':'delete','index':s.sel})
            elif n[0] in 'XYZ' and len(n)==2: o['pos']['XYZ'.index(n[0])]+=.1 if n[1]=='+' else -.1
            elif n=='Rotate': o['rot']=(o['rot']+15)%360
            elif n in ('Wide','Deep','Tall'): o['size'][['Wide','Deep','Tall'].index(n)]+=.1
            elif n=='Smaller': o['size']=[max(.05,v*.8) for v in o['size']]
        s.view.draw()
    def run_cmd(s,c):
        try:
            k=c['cmd']
            if k=='add':
                s.scene.append(model.new(c.get('kind','box'),c.get('size'),c.get('pos'),c.get('rot',0),c.get('tile_type'))); s.sel=len(s.scene)-1
                out='added object %d'%s.sel
            elif k in ('transform','delete'):
                i=c['index']
                if not 0<=i<len(s.scene): raise ValueError('no object %s'%i)
                if k=='delete': s.scene.pop(i); s.sel=len(s.scene)-1
                else:
                    for f in ('pos','size','rot'):
                        if c.get(f) is not None: s.scene[i][f]=c[f]
                out='done'
            elif k=='export':
                f=c.get('format','fbx'); name='model_%d.%s'%(time.time(),f)
                s.save(name, (model.fbx if f=='fbx' else model.obj)(s.scene)); out='saved '+name
            else: out=json.dumps(s.scene)
        except Exception as e: out='error: %s'%e
        s.status.text=out[:60]; s.view.draw(); return out
    def save(s,name,text):
        if platform!='android':
            open(name,'w').write(text); return
        from jnius import autoclass
        act=autoclass('org.kivy.android.PythonActivity').mActivity
        cv=autoclass('android.content.ContentValues')()
        cv.put('_display_name',name); cv.put('mime_type','application/octet-stream')
        res=act.getContentResolver()
        uri=res.insert(autoclass('android.provider.MediaStore$Downloads').EXTERNAL_CONTENT_URI,cv)
        st=res.openOutputStream(uri); st.write(text.encode()); st.close()
    def connect(s,url):
        first=not s.url; s.url=url.strip().rstrip('/')
        if first and s.url: threading.Thread(target=s.poll,daemon=True).start()
    def poll(s):
        import certifi
        ctx=ssl.create_default_context(cafile=certifi.where())
        def call(path,data=None):
            r=urllib.request.Request(s.url+path, data=json.dumps(data).encode() if data else None,
                                     headers={'Content-Type':'application/json'})
            return json.load(urllib.request.urlopen(r,timeout=40,context=ctx))
        while True:
            try:
                c=call('/pull')
                if c:
                    done=threading.Event(); box=[]
                    Clock.schedule_once(lambda dt: (box.append(s.run_cmd(c)), done.set()))
                    if done.wait(20): call('/push',{'id':c['id'],'out':box[0]})
                time.sleep(1)
            except Exception as e:
                msg=str(e)[:60]; Clock.schedule_once(lambda dt: setattr(s.status,'text',msg)); time.sleep(5)
    def on_pause(s): return True

Modeller().run()
