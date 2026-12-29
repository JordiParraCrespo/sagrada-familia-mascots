"""mascots too far away for modelled fur: their bare felt takes on what the fur looks like from afar: deeper in colour, mottled, without the pale sheen.
the mascots are copies of three shapes, so an object index cannot tell them apart: the distance from the camera decides. plate2.furry sets where modelled pile ends (limit)"""
import bpy,crew
GAIN=(1.06,.91,.60);SHEEN=.12;MOTT=.25;LIFT=0.
def _nodes(m):return m.node_tree.nodes,m.node_tree.links
def put(gain=None,sheen=None,mott=None):
    gain=gain or GAIN;sheen=SHEEN if sheen is None else sheen;mott=MOTT if mott is None else mott;done=[]
    for m in bpy.data.materials:
        if m.name.split('.')[0] not in('felt','felta','feltl') or not m.use_nodes:continue
        N,L=_nodes(m);b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
        for n in [n for n in N if n.name.startswith('far_')]:
            if n.name=='far_mix':
                src=n.inputs[6].links[0].from_socket if n.inputs[6].is_linked else None
                if src:L.new(src,b.inputs['Base Color'])
        for n in [n for n in N if n.name.startswith('far_')]:N.remove(n)
        src=b.inputs['Base Color'].links[0].from_socket
        def new(t,k,**a):
            n=N.new(t);n.name='far_'+k
            for q,v in a.items():setattr(n,q,v)
            return n
        cd=new('ShaderNodeCameraData','info');lim=new('ShaderNodeValue','limit');lim.outputs[0].default_value=131.;gt=new('ShaderNodeMath','beyond',operation='GREATER_THAN');L.new(cd.outputs['View Distance'],gt.inputs[0]);L.new(lim.outputs[0],gt.inputs[1]);tc=new('ShaderNodeTexCoord','tc');no=new('ShaderNodeTexNoise','noise');no.inputs['Scale'].default_value=4.2;no.inputs['Detail'].default_value=4.;no.inputs['Roughness'].default_value=.62;L.new(tc.outputs['Object'],no.inputs['Vector'])
        rg=new('ShaderNodeMapRange','range');rg.inputs[1].default_value=.32;rg.inputs[2].default_value=.68;rg.inputs[3].default_value=1-mott;rg.inputs[4].default_value=1+mott;L.new(no.outputs[0],rg.inputs[0])
        ml=new('ShaderNodeVectorMath','gain',operation='MULTIPLY');ml.inputs[1].default_value=gain;sc=new('ShaderNodeVectorMath','scale',operation='SCALE');mx=new('ShaderNodeMix','mix',data_type='RGBA')
        L.new(src,ml.inputs[0]);L.new(ml.outputs[0],sc.inputs[0]);L.new(rg.outputs[0],sc.inputs['Scale']);L.new(gt.outputs[0],mx.inputs[0]);L.new(src,mx.inputs[6]);L.new(sc.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color'])
        s=new('ShaderNodeMapRange','sheen');s.inputs[1].default_value=0;s.inputs[2].default_value=1;s.inputs[3].default_value=.4;s.inputs[4].default_value=sheen;L.new(gt.outputs[0],s.inputs[0]);L.new(s.outputs[0],b.inputs['Sheen Weight']);done.append(m.name)
    print('far look for',done)
def limit(d):
    for m in bpy.data.materials:
        if m.use_nodes and m.name.split('.')[0] in('felt','felta','feltl'):
            n=m.node_tree.nodes.get('far_limit')
            if n:n.outputs[0].default_value=d
