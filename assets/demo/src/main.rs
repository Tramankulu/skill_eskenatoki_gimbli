// Standalone desktop visual slice (not a modification of the original game).
use macroquad::prelude::*;
use macroquad::miniquad::{Comparison, CullFace, PipelineParams};
use serde::Deserialize;
use std::path::Path;

#[derive(Deserialize)]
struct BoxCollider { #[serde(default)] id:String, min: [f32;3], max: [f32;3] }
#[derive(Deserialize)]
struct Spawn { position:[f32;3] }
#[derive(Deserialize)]
struct WalkSurface { rect:[f32;4], height:f32 }
#[derive(Deserialize)]
struct MapData { colliders:Vec<BoxCollider>, spawns:Vec<Spawn>, #[serde(default)] floor_regions:Vec<[f32;4]>, #[serde(default)] walk_surfaces:Vec<WalkSurface> }

const VS:&str = r#"#version 100
attribute vec3 position;
attribute vec2 texcoord;
attribute vec4 color0;
uniform mat4 Model;
uniform mat4 Projection;
varying lowp vec4 tint;
varying mediump vec2 uv;
void main() {
    gl_Position=Projection*Model*vec4(position,1.0);
    tint=color0/255.0; uv=texcoord;
}"#;
const FS:&str = r#"#version 100
precision mediump float;
varying lowp vec4 tint;
varying mediump vec2 uv;
uniform sampler2D Texture;
void main() {
    vec4 c=texture2D(Texture,fract(uv))*tint;
    if(c.a<0.46) discard;
    gl_FragColor=vec4(c.rgb,1.0);
}"#;

fn texture(data:&gltf::image::Data)->Texture2D {
    use gltf::image::Format::*;
    let rgba:Vec<u8>=match data.format {
        R8G8B8A8=>data.pixels.clone(),
        R8G8B8=>data.pixels.chunks_exact(3).flat_map(|p|[p[0],p[1],p[2],255]).collect(),
        R8=>data.pixels.iter().flat_map(|x|[*x,*x,*x,255]).collect(),
        R8G8=>data.pixels.chunks_exact(2).flat_map(|p|[p[0],p[0],p[0],p[1]]).collect(),
        _=>panic!("unsupported image format in demo"),
    };
    let t=Texture2D::from_rgba8(data.width.try_into().unwrap(),data.height.try_into().unwrap(),&rgba);
    t.set_filter(FilterMode::Linear); t
}
fn linear_to_srgb(x:f32)->f32 {
    if x<=0.0031308 {12.92*x} else {1.055*x.powf(1.0/2.4)-0.055}
}
// This asset uses world-space static meshes with identity node transforms.
// For general GLB assets use your existing importer (hierarchical transforms, skinning).
fn load_glb(path:&Path)->Vec<Mesh> {
    let (doc,buffers,images)=gltf::import(path).expect("cannot open GLB");
    let textures:Vec<_>=images.iter().map(texture).collect();
    let mut out=Vec::new();
    for mesh in doc.meshes() {
        for p in mesh.primitives() {
            let r=p.reader(|b|Some(&buffers[b.index()].0));
            let pos:Vec<_>=r.read_positions().expect("positions").collect();
            let uv:Vec<_>=r.read_tex_coords(0).map(|a|a.into_f32().collect()).unwrap_or_else(||vec![[0.,0.];pos.len()]);
            let mat=p.material().pbr_metallic_roughness();
            let f=mat.base_color_factor();
            let color=Color::new(linear_to_srgb(f[0]),linear_to_srgb(f[1]),linear_to_srgb(f[2]),f[3]);
            let tex=mat.base_color_texture().map(|t|textures[t.texture().source().index()].clone());
            let indices:Vec<u32>=r.read_indices().map(|i|i.into_u32().collect()).unwrap_or_else(||(0..pos.len() as u32).collect());
            // Expand triangles and split into <= 65535 vertices (Macroquad u16 indices).
            for chunk in indices.chunks(60000) {
                let vertices=chunk.iter().map(|&i|{let v=pos[i as usize];let t=uv[i as usize];Vertex::new(v[0],v[1],v[2],t[0],t[1],color)}).collect();
                out.push(Mesh{vertices,indices:(0..chunk.len() as u16).collect(),texture:tex.clone()});
            }
        }
    }
    out
}
const RADIUS:f32=0.30;
const MAX_STEP:f32=0.205;
fn inside(r:&[f32;4], x:f32,z:f32)->bool { x>=r[0]-0.00001 && x<=r[2]+0.00001 && z>=r[1]-0.00001 && z<=r[3]+0.00001 }
fn supported(data:&MapData,x:f32,z:f32,y:f32)->bool {
    (y.abs()<=MAX_STEP && (data.floor_regions.is_empty() || data.floor_regions.iter().any(|r|inside(r,x,z)))) ||
    data.walk_surfaces.iter().any(|s|(s.height-y).abs()<=MAX_STEP && inside(&s.rect,x,z))
}
fn blocked(p:Vec3, data:&MapData)->bool {
    for (dx,dz) in [(0.,0.),(RADIUS,0.),(-RADIUS,0.),(0.,RADIUS),(0.,-RADIUS)]{
        if !supported(data,p.x+dx,p.z+dz,p.y){return true;}
    }
    data.colliders.iter().any(|b| b.max[1]>p.y+0.10 && b.min[1]<p.y+1.8 &&
        !(b.id.starts_with("walk_surface_") && b.max[1]<=p.y+MAX_STEP) &&
        p.x+RADIUS>b.min[0]+0.00001 && p.x-RADIUS<b.max[0]-0.00001 &&
        p.z+RADIUS>b.min[2]+0.00001 && p.z-RADIUS<b.max[2]-0.00001)
}
fn move_step(feet:Vec3, delta:Vec3,data:&MapData)->Vec3 {
    let dst=feet+delta;
    let mut heights=Vec::new();
    if feet.y.abs()<=MAX_STEP && (data.floor_regions.is_empty() || data.floor_regions.iter().any(|r|inside(r,dst.x,dst.z))){heights.push(0.0);}
    for s in &data.walk_surfaces {
        if (s.height-feet.y).abs()<=MAX_STEP && inside(&s.rect,dst.x,dst.z){heights.push(s.height);}
    }
    heights.sort_by(|a,b|b.total_cmp(a));
    for h in heights {
        let p=vec3(dst.x,h,dst.z);
        if !blocked(p,data){return p;}
    }
    feet
}
#[macroquad::main("Rue des Tilleuls - Eginbeharraren Deia")]
async fn main() {
    let path=Path::new(env!("CARGO_MANIFEST_DIR")).join("../assets");
    let map=load_glb(&path.join("rue_des_tilleuls.glb"));
    let sky=load_glb(&path.join("rue_sky.glb"));
    let data:MapData=serde_json::from_slice(&std::fs::read(path.join("rue_des_tilleuls.json")).unwrap()).unwrap();
    let mut feet=Vec3::from_array(data.spawns[0].position);
    let mut yaw=0.0f32;let mut pitch=0.0f32;
    let material=load_material(ShaderSource::Glsl{vertex:VS,fragment:FS},
        MaterialParams{pipeline_params:PipelineParams{depth_test:Comparison::LessOrEqual,depth_write:true,cull_face:CullFace::Nothing,..Default::default()},..Default::default()}).expect("shader");
    let mut grabbed=false;
    loop {
        if is_key_pressed(KeyCode::Escape) {grabbed=false;set_cursor_grab(false);show_mouse(true);}
        if is_mouse_button_pressed(MouseButton::Left) {grabbed=true;set_cursor_grab(true);show_mouse(false);}
        let dt=get_frame_time().min(0.05);
        if grabbed {let d=mouse_delta_position();yaw+=d.x*3.0;pitch=(pitch-d.y*3.0).clamp(-1.3,1.3);}
        if is_key_down(KeyCode::Left){yaw-=1.6*dt;} if is_key_down(KeyCode::Right){yaw+=1.6*dt;}
        if is_key_down(KeyCode::Up){pitch=(pitch+1.2*dt).min(1.3);} if is_key_down(KeyCode::Down){pitch=(pitch-1.2*dt).max(-1.3);}
        let forward=vec3(yaw.sin(),0.,-yaw.cos());let right=vec3(yaw.cos(),0.,yaw.sin());
        let mut v=Vec3::ZERO;
        if is_key_down(KeyCode::W)||is_key_down(KeyCode::Z){v+=forward;}
        if is_key_down(KeyCode::S){v-=forward;}
        if is_key_down(KeyCode::D){v+=right;}
        if is_key_down(KeyCode::A)||is_key_down(KeyCode::Q){v-=right;}
        let v=v.normalize_or_zero()*3.4*dt;
        feet=move_step(feet,vec3(v.x,0.,0.),&data);
        feet=move_step(feet,vec3(0.,0.,v.z),&data);
        if is_key_pressed(KeyCode::R){feet=Vec3::from_array(data.spawns[0].position);yaw=0.;pitch=0.;}
        let eye=feet+vec3(0.,1.68,0.);let dir=vec3(yaw.sin()*pitch.cos(),pitch.sin(),-yaw.cos()*pitch.cos());
        clear_background(SKYBLUE);
        set_camera(&Camera3D{position:eye,target:eye+dir,up:Vec3::Y,fovy:65.0_f32.to_radians(),z_far:350.,..Default::default()});
        gl_use_material(&material);
        for m in &sky {draw_mesh(m);}
        for m in &map {draw_mesh(m);}
        gl_use_default_material();
        set_default_camera();
        draw_text("WASD/ZQSD · flechas o clic + raton · R reiniciar · ESC liberar",14.,25.,20.,WHITE);
        next_frame().await
    }
}
