"""the fibres of the plush: polyester threads let light through and shine a little along their length. mode A: as so far (opaque and matt), B: with light going through, C: as a hair of the film people"""
import bpy
def fibre(mode='B',through=.38,sheen=.10,dye=(1.,1.,1.),rough=.38,radial=.55,lift=(1.,1.,1.),pass_=.30,cloth=(1.,1.,1.)):
    n=0
    for m in bpy.data.materials:
        if m.name.split('.')[0] not in('fuzz','fuzza','fuzzl') or not m.use_nodes:continue
        t=m.node_tree;P=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');grp=next(x for x in t.nodes if x.type=='GROUP' and x.outputs and any(l.to_node.type=='OUTPUT_MATERIAL' for l in x.outputs[0].links))
        for x in [x for x in t.nodes if x.name.startswith('fb_')]:t.nodes.remove(x)
        def N(k,name,**kw):
            x=t.nodes.new(k);x.name='fb_'+name
            for a,b in kw.items():setattr(x,a,b)
            return x
        col=P.inputs['Base Color'].links[0].from_socket if P.inputs['Base Color'].links else None
        out=P.outputs[0]
        if mode=='B':
            tr=N('ShaderNodeBsdfTranslucent','tr');t.links.new(col,tr.inputs['Color']);mx=N('ShaderNodeMixShader','mx');mx.inputs[0].default_value=through;t.links.new(P.outputs[0],mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);out=mx.outputs[0]
            if sheen:
                h=N('ShaderNodeBsdfHair','hr',component='Reflection');h.inputs['Color'].default_value=(1.,.86,.76,1);h.inputs['RoughnessU'].default_value=.32;h.inputs['RoughnessV'].default_value=.75;m2=N('ShaderNodeMixShader','m2');m2.inputs[0].default_value=sheen;t.links.new(out,m2.inputs[1]);t.links.new(h.outputs[0],m2.inputs[2]);out=m2.outputs[0]
        elif mode=='C':
            h=N('ShaderNodeBsdfHairPrincipled','hp');h.parametrization='COLOR';t.links.new(col,h.inputs['Color']);h.inputs['Roughness'].default_value=.45;h.inputs['Radial Roughness'].default_value=.55;h.inputs['IOR'].default_value=1.55;out=h.outputs[0]
        elif mode in('H','K'): # hair all the way (K: only a share of it, through, the rest as matt threads that let some light pass): light goes through the threads and from one to the next; dye: what is added to their colour, for the many turns of the light make a pale one of it
            mu=N('ShaderNodeMix','mu',data_type='RGBA',blend_type='MULTIPLY');mu.inputs[0].default_value=1.;A=[x for x in mu.inputs if x.type=='RGBA'];t.links.new(col,A[0]);A[1].default_value=(*dye,1)
            h=N('ShaderNodeBsdfHairPrincipled','hp');h.parametrization='COLOR';t.links.new([x for x in mu.outputs if x.type=='RGBA'][0],h.inputs['Color']);h.inputs['Roughness'].default_value=rough;h.inputs['Radial Roughness'].default_value=radial;h.inputs['IOR'].default_value=sheen;out=h.outputs[0]
            rl=P.inputs['Roughness'].links # fur soaked by the pond: the old material makes it smoother there, so do the threads
            if rl:
                mr=N('ShaderNodeMapRange','wr');mr.inputs[1].default_value=.28;mr.inputs[2].default_value=.90;mr.inputs[3].default_value=.16;mr.inputs[4].default_value=rough;t.links.new(rl[0].from_socket,mr.inputs[0]);t.links.new(mr.outputs[0],h.inputs['Roughness'])
            if mode=='K':
                li=N('ShaderNodeMix','li',data_type='RGBA',blend_type='MULTIPLY',clamp_result=True);li.inputs[0].default_value=1.;A=[x for x in li.inputs if x.type=='RGBA'];t.links.new(col,A[0]);A[1].default_value=(*lift,1);lc=[x for x in li.outputs if x.type=='RGBA'][0]
                d=N('ShaderNodeBsdfDiffuse','df');t.links.new(lc,d.inputs['Color']);tr=N('ShaderNodeBsdfTranslucent','tr');t.links.new(lc,tr.inputs['Color']);m1=N('ShaderNodeMixShader','m1');m1.inputs[0].default_value=pass_;t.links.new(d.outputs[0],m1.inputs[1]);t.links.new(tr.outputs[0],m1.inputs[2])
                mx=N('ShaderNodeMixShader','mx');mx.inputs[0].default_value=through;t.links.new(m1.outputs[0],mx.inputs[1]);t.links.new(h.outputs[0],mx.inputs[2]);out=mx.outputs[0]
        elif mode in('D','E','F'): # through: share of the hair; sheen: its index of refraction (how strongly the skin of the thread mirrors)
            sat=N('ShaderNodeHueSaturation','hs');sat.inputs['Saturation'].default_value=1.30;sat.inputs['Value'].default_value=1.;t.links.new(col,sat.inputs['Color'])
            h=N('ShaderNodeBsdfHairPrincipled','hp');h.parametrization='COLOR';t.links.new(sat.outputs[0],h.inputs['Color']);h.inputs['Roughness'].default_value=.38;h.inputs['Radial Roughness'].default_value=.55;h.inputs['IOR'].default_value=sheen
            tr=N('ShaderNodeBsdfTranslucent','tr');t.links.new(col,tr.inputs['Color']);m1=N('ShaderNodeMixShader','m1');m1.inputs[0].default_value=.30;t.links.new(P.outputs[0],m1.inputs[1]);t.links.new(tr.outputs[0],m1.inputs[2])
            mx=N('ShaderNodeMixShader','mx');mx.inputs[0].default_value=through;t.links.new(m1.outputs[0],mx.inputs[1]);t.links.new(h.outputs[0],mx.inputs[2]);out=mx.outputs[0]
        elif mode=='G': # threads that shine in their own colour
            tr=N('ShaderNodeBsdfTranslucent','tr');t.links.new(col,tr.inputs['Color']);m1=N('ShaderNodeMixShader','m1');m1.inputs[0].default_value=.30;t.links.new(P.outputs[0],m1.inputs[1]);t.links.new(tr.outputs[0],m1.inputs[2])
            h=N('ShaderNodeBsdfHair','hr',component='Reflection');h.inputs['Color'].default_value=(1.,.50,.30,1);h.inputs['RoughnessU'].default_value=.22;h.inputs['RoughnessV'].default_value=.60;mx=N('ShaderNodeMixShader','mx');mx.inputs[0].default_value=through;t.links.new(m1.outputs[0],mx.inputs[1]);t.links.new(h.outputs[0],mx.inputs[2]);out=mx.outputs[0]
        t.links.new(out,grp.inputs[0]);n+=1
    print('fibres',mode,'materials',n,flush=True)
    for m in bpy.data.materials: # the cloth under the pile, brighter as well: what passes the threads comes back from it
        if m.name.split('.')[0] not in('felt','felta','feltl') or not m.use_nodes:continue
        t=m.node_tree;P=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED');I=P.inputs['Base Color'];far=t.nodes.get('far_mix')
        if not I.links:continue
        if I.links[0].from_node.name.startswith('fb_'): # first version: it sat behind the far look
            old=I.links[0].from_node;t.links.new([x for x in old.inputs if x.type=='RGBA'][0].links[0].from_socket,I);t.nodes.remove(old)
        if far:I=far.inputs[6] # only the near look; mascots without modelled pile keep their colour
        src=I.links[0].from_socket
        if src.node.name.startswith('fb_'):
            old=src.node;src=[x for x in old.inputs if x.type=='RGBA'][0].links[0].from_socket;t.links.new(src,I);t.nodes.remove(old)
        if mode=='K' and tuple(cloth)!=(1.,1.,1.):
            li=t.nodes.new('ShaderNodeMix');li.name='fb_cl';li.data_type='RGBA';li.blend_type='MULTIPLY';li.clamp_result=True;li.inputs[0].default_value=1.;A=[x for x in li.inputs if x.type=='RGBA'];t.links.new(src,A[0]);A[1].default_value=(*cloth,1);t.links.new([x for x in li.outputs if x.type=='RGBA'][0],I)
def best():
    """chosen from trial pictures of raft, carver and crown: soft, lit through, and on average still Claude's orange"""
    fibre('K',.55,1.22,(1.,.86,.64),.50,.70,(1.16,1.38,1.62),.30,(1.22,1.36,1.42))
