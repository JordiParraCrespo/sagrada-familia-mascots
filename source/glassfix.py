"""church windows of small leaded panes, each at its own slight angle, instead of one wavy sheet that mirrors the sky like crumpled foil.  put() in the renderer's scene"""
def material():
    from mats import reg
    @reg('glass')
    def _(g,n):
        P=g.pos();s=g.sep(g.uv());u,v=s[0],s[1];bar=g.m('MINIMUM',g.m('PINGPONG',u,.45),g.m('PINGPONG',v,.45));lead=g.m('MINIMUM',g.m('PINGPONG',u,.1125),g.m('PINGPONG',v,.1125))
        cell=g.n('ShaderNodeCombineXYZ',{0:g.m('FLOOR',g.m('DIVIDE',u,.225)),1:g.m('FLOOR',g.m('DIVIDE',v,.225)),2:0.}).outputs[0];w=g.n('ShaderNodeTexWhiteNoise',{'Vector':cell}).outputs['Color'];big=g.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':2.2}).outputs['Color']
        tint=g.n('ShaderNodeHueSaturation',{'Color':g.mix(.45,big,w),'Saturation':.45,'Value':.10}).outputs[0];c=g.mix(.45,tint,(.008,.010,.013));solid=g.m('MAXIMUM',g.rng(bar,.030,.024),g.rng(lead,.0115,.0075));c=g.mix(solid,c,(.040,.039,.037))
        N=g.n('ShaderNodeNewGeometry').outputs['Normal'];t=g.vm('MULTIPLY',g.vm('SUBTRACT',w,(.5,.5,.5)),(.085,.085,.085));N=g.vm('NORMALIZE',g.vm('ADD',N,t),(0.,0.,0.));wave=g.noise(P,7.,2)
        g.set(Base_Color=c,Roughness=g.add(g.mul(solid,.45),g.rng(g.noise(P,3.,2),.3,.7,.06,.16)),Normal=g.bump(g.add(g.mul(wave,.0012),g.mul(solid,.004)),1.,1.,N));g.b.inputs['Specular IOR Level'].default_value=.55
def put():
    import bpy,importlib
    from mats import M
    old=[m for m in bpy.data.materials if m.name.split('.')[0]=='glass'];material()
    for m in old:m.name='gone_glass'
    new=M('glass');n=0
    for me in bpy.data.meshes:
        for i,m in enumerate(me.materials):
            if m in old:me.materials[i]=new;n+=1
    print('windows with leaded panes: meshes',n)
