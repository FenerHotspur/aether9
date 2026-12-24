# Blender'ın kendi gürültü gidericisi (Open Image Denoise), dizi -> dizi. Ek paket yok.
import bpy,numpy as np,os
def oidn(a):
    h,w=a.shape[:2];im=bpy.data.images.new('oi',w,h,float_buffer=True);im.colorspace_settings.name='Non-Color';q=np.ones((h,w,4),np.float32);q[:,:,:3]=a[::-1];im.pixels.foreach_set(q.ravel());im.filepath_raw='/tmp/_oi.exr';im.file_format='OPEN_EXR';im.save()
    s=bpy.data.scenes.new('OI');i2=bpy.data.images.load('/tmp/_oi.exr',check_existing=False);i2.colorspace_settings.name='Non-Color';g=bpy.data.node_groups.new('oi','CompositorNodeTree');s.compositing_node_group=g;s.render.use_compositing=True;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.view_settings.view_transform='Raw'
    g.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');n=g.nodes.new('CompositorNodeImage');n.image=i2;d=g.nodes.new('CompositorNodeDenoise');o=g.nodes.new('NodeGroupOutput');g.links.new(n.outputs[0],d.inputs[0]);g.links.new(d.outputs[0],o.inputs[0])
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(c);s.camera=c;s.render.engine='CYCLES';s.cycles.samples=1;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32';s.render.filepath='/tmp/_oo.exr';bpy.ops.render.render(write_still=True,scene=s.name)
    r=bpy.data.images.load('/tmp/_oo.exr',check_existing=False);r.colorspace_settings.name='Non-Color';z=np.empty(w*h*4,np.float32);r.pixels.foreach_get(z);bpy.data.scenes.remove(s);[bpy.data.images.remove(x) for x in(im,i2,r)];return z.reshape(h,w,4)[::-1,:,:3].copy()
if __name__=='__main__':
    rng=np.random.default_rng(1);a=np.zeros((256,256,3),np.float32);a[:,:128]=.3;a[60:120,40:200]=.9;b=a+rng.normal(0,.15,a.shape).astype(np.float32);c=oidn(np.maximum(b,0));print(np.abs(b-a).mean(),np.abs(c-a).mean(),c.mean(),a.mean())
