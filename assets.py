# Fetches the CC0 Poly Haven assets used by the scenes. Usage: python3 assets.py [dir]
import json,sys,os,urllib.request as u,concurrent.futures as c
D=sys.argv[1] if len(sys.argv)>1 else 'assets'
MODELS="""sofa_03 modern_arm_chair_01 modern_coffee_table_02 throw_pillows_01 potted_plant_01 potted_plant_02 modern_wooden_cabinet
television_02 desk_lamp_arm_01 modern_ceiling_lamp_01 decorative_book_set_01 hanging_picture_frame_01 hanging_picture_frame_03
ceramic_vase_01 wooden_bowl_01 namaqualand_cliff_01 namaqualand_cliff_02 namaqualand_boulders_01 namaqualand_stones_01 namaqualand_rocks_01
modular_electricity_poles modular_industrial_pipes_01 covered_car searsia_burchellii side_table_01 Drill_01 metal_toolbox screwdriver wooden_ladder_02 dining_table dining_chair_02
brass_diya_lantern Lantern_01 brass_pot_01 brass_vase_01 brass_vase_03 wooden_lantern_01""".split()
TEX="herringbone_parquet painted_plaster_wall rough_linen waffle_pique_cotton marble_01 granular_concrete gravel_concrete asphalt_pit_lane asphalt_02 gravel_stones dry_ground_rocks gravelly_sand rock_face_03 cliff_side garage_floor hangar_concrete_floor green_metal_rust metal_plate raw_plank_wall brushed_concrete concrete_wall_008 rocky_trail white_rough_plaster rusty_metal_02 dirty_carpet cotton_jersey denim_fabric_04 interior_tiles brown_leather stretch_poplin caban coral_stone_wall patio_tiles white_sandstone_bricks_03 black_walnut_veneer_02 rosewood_veneer1 oak_wood_planks plywood velour_velvet wool_boucle interlocking_concrete_pavers".split()
FINE={'granular_concrete','gravel_concrete','rock_face_03','dry_ground_rocks'}      # seen close: full size
HDRI={'goegap':'8k','goegap_road':'8k','klippad_sunrise_2':'8k','kiara_1_dawn':'8k','machine_shop_02':'4k','industrial_workshop_foundry':'4k','industrial_pipe_and_valve_01':'4k','hotel_rooftop_balcony':'4k','homecoming_center_rooftop':'4k','qwantani_dusk_2_puresky':'4k','qwantani_dusk_1_puresky':'4k','qwantani_moonrise_puresky':'4k'}
H={'User-Agent':'film-assets/1.0'}
def get(url,p,size=None):
    if os.path.exists(p) and (size is None or os.path.getsize(p)==size): return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(4):
        try:
            b=u.urlopen(u.Request(url,headers=H),timeout=90).read(); open(p+'.tmp','wb').write(b); os.replace(p+'.tmp',p); return      # never writes through a link
        except Exception as e: err=e
    raise SystemExit(f'failed {url}: {err}')
def model(i):
    d=json.load(u.urlopen(u.Request('https://api.polyhaven.com/files/'+i,headers=H),timeout=30))
    b=d['blend']['2k']['blend']; out=[(b['url'],f'{D}/{i}/{i}.blend',b['size'])]
    out+=[(x['url'],f'{D}/{i}/{k}',x['size']) for k,x in b.get('include',{}).items()]
    return out
def tex(i):
    d=json.load(u.urlopen(u.Request('https://api.polyhaven.com/files/'+i,headers=H),timeout=30)); out=[]
    z='4k' if i in FINE and not os.environ.get('HDR') else '2k'
    for k in ('Diffuse','nor_gl','Rough','AO','Displacement'):
        if k in d:
            f=d[k][z].get('jpg') or d[k][z].get('png'); out.append((f['url'],f"{D}/tex/{i}_{k}.{f['url'].split('.')[-1]}",f['size']))
    return out
def hdri(kv):
    i,r=kv; r=os.environ.get('HDR',r) if r=='8k' else r; d=json.load(u.urlopen(u.Request('https://api.polyhaven.com/files/'+i,headers=H),timeout=30)); f=d['hdri'][r]['hdr']
    return [(f['url'],f'{D}/hdri/{i}.hdr',f['size'])]
if __name__=='__main__':
    with c.ThreadPoolExecutor(8) as p:
        jobs=[j for l in p.map(model,MODELS) for j in l]
        jobs+=[j for l in p.map(tex,TEX) for j in l]+[j for l in p.map(hdri,HDRI.items()) for j in l]
        list(p.map(lambda j:get(*j),jobs))
    print('ok',len(jobs),'files')
