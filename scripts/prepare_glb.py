from pathlib import Path
import struct,json
root=Path(__file__).resolve().parents[1];cfg=json.loads((root/'source/scene.json').read_text());p=root/'assets'/(cfg['slug']+'.glb')
b=p.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);bs,typ=struct.unpack_from('<I4s',b,20+n);assert typ==b'BIN\0'
if j.get('materials') and all('KHR_materials_unlit' in m.get('extensions',{}) for m in j['materials']):
    print('GLB already prepared; no changes made.');raise SystemExit(0)
data=bytearray(b[28+n:28+n+bs])
j.setdefault('extensionsUsed',[]).append('KHR_materials_unlit') if 'KHR_materials_unlit' not in j.get('extensionsUsed',[]) else None
for m in j['materials']:
    name=m['name'];fac=m.pop('emissiveFactor',[1,1,1]);tex=m.pop('emissiveTexture',None)
    m['extensions']={'KHR_materials_unlit':{}}
    m['pbrMetallicRoughness']={'baseColorFactor':[1,1,1,1] if tex else [*fac,1],'metallicFactor':0,'roughnessFactor':1}
    if tex:m['pbrMetallicRoughness']['baseColorTexture']=tex
    m['doubleSided']=True
    if name.startswith('plant') or name=='canopy':
        assert tex
        index=j['textures'][tex['index']]['source']
        png=(root/'assets/textures'/f'{name}.png').read_bytes()
        while len(data)%4:data.append(0)
        vi=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':len(png)})
        data.extend(png);j['images'][index]={'bufferView':vi,'mimeType':'image/png','name':name}
        m['alphaMode']='MASK';m['alphaCutoff']=.46
while len(data)%4:data.append(0)
j['buffers'][0]['byteLength']=len(data)
q=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();q+=b' '*((-len(q))%4)
p.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(q)+len(data))+struct.pack('<I4s',len(q),b'JSON')+q+struct.pack('<I4s',len(data),b'BIN\0')+data)
