# downloads the CC0 surfaces, plants, props and the sky from Poly Haven into the current folder (files/, tex/, mod/, hdr/)
import json,os,subprocess,sys,concurrent.futures as cf
os.makedirs('files',exist_ok=True)
def curl(u,o):
    if os.path.exists(o) and os.path.getsize(o)>0:return o
    os.makedirs(os.path.dirname(o),exist_ok=True)
    for _ in range(3):
        r=subprocess.run(['curl','-sf','-m','600','-o',o+'.part',u])
        if r.returncode==0:os.replace(o+'.part',o);return o
    return 'FAIL '+u
def files(a):
    f=f'files/{a}.json'
    if not os.path.exists(f):subprocess.run(['curl','-sf','-m','40','-o',f,f'https://api.polyhaven.com/files/{a}'])
    return json.load(open(f))
def tex(a,res='2k'):
    j=files(a);J=[]
    for m,names in(('diff',('Diffuse','diffuse','Color')),('nor',('nor_gl',)),('rough',('Rough','rough')),('disp',('Displacement','displacement')),('ao',('AO','ao'))):
        for n in names:
            if n in j:
                d=j[n].get(res) or j[n].get('1k') or list(j[n].values())[0];e='jpg' if 'jpg' in d else 'png';J.append((d[e]['url'],f'tex/{a}/{m}.{e}'));break
    return J
def model(a,res='1k'):
    j=files(a);d=j['blend'].get(res) or list(j['blend'].values())[0];d=d['blend'];J=[(d['url'],f'mod/{a}/{a}.blend')]
    for p,v in d.get('include',{}).items():J.append((v['url'],f'mod/{a}/{p}'))
    return J
T='''medieval_blocks_03 seaworn_sandstone_brick stone_brick_wall_001 sandstone_blocks_08 stone_tile_wall white_sandstone_blocks_02 rock_face_03 worn_rock_natural_01 defense_wall_02 concrete_wall_007 brushed_concrete concrete_layers_02 grey_plaster_02 grey_plaster_03 rough_plasterbrick_05 yellow_plaster white_plaster_02 beige_wall_002 clay_roof_tiles_02 red_plaster_weathered square_concrete_pavers aerial_asphalt_01 asphalt_07 patterned_concrete_pavers concrete_tiles_02 large_square_pattern_01 park_dirt sandy_gravel_02 gravel_floor leafy_grass forrest_ground_01 raw_plank_wall brown_planks_09 weathered_brown_planks bark_willow_02 bark_brown_02 rusty_metal_02 rust_coarse_01 blue_metal_plate corrugated_iron hessian_230 rough_linen'''.split()
M='''gothic_statue jacaranda_tree tree_small_02 island_tree_01 island_tree_02 shrub_02 fern_02 grass_medium_01 grass_medium_02 weed_plant_02 periwinkle_plant trowel_01 cross_pein_hammer sledgehammer_01 cement_bag street_lamp_01 covered_car wooden_crate_01 Barrel_01 exterior_aircon_unit potted_plant_01 lion_head namaqualand_boulder_02 rock_moss_set_01 wooden_ladder metal_toolbox Megaphone_01 modular_street_seating concrete_road_barrier_02 picke_dirty_01'''.split()
J=[('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/16k/kloofendal_48d_partly_cloudy_puresky_16k.hdr','hdr/sky_16k.hdr'),
   ('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/8k/table_mountain_1_puresky_8k.hdr','hdr/sky_8k.hdr')]
def safe(f,a):
    try:return f(a)
    except Exception as e:print('ERR',a,repr(e)[:120],flush=True);return []
with cf.ThreadPoolExecutor(8) as p:
    for r in p.map(lambda a:safe(tex,a),T):J+=r
    for r in p.map(lambda a:safe(model,a),M):J+=r
print(len(J),'files',flush=True)
with cf.ThreadPoolExecutor(8) as p:
    n=0
    for r in p.map(lambda a:curl(*a),J):
        n+=1
        if r.startswith('FAIL'):print(r,flush=True)
        if n%40==0:print(n,flush=True)
print('ALLDONE',flush=True)
