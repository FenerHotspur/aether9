# Köşe sokak önizlemesi (Blender; oyun görüntüsü değildir).  python3 Tools/a9_kose_onizle.py
import bpy,math
s=open('/home/claude/aether9/Tools/a9_pk_onizle.py').read();exec(s[:s.index("P=al(")])
MK=mt('T_KB_Kose',0);MK.node_tree.nodes['Math'].inputs[1].default_value=.2;MK.node_tree.nodes['Math.001'].inputs[1].default_value=2.2
for n,x in(('Kafe',117.2),('Tugla',106.6),('Sinema',96.3)): o=al('SM_KB_'+n,MK);o.location=(x,-10.45,.01);o.rotation_euler[2]=math.pi
al('SM_KB_Kose',MK);al('SM_KB_Park',MP)
exec(s[s.index("gz=bpy"):s.index("for i,(y0,b0)")].replace("(60,-20,-.03),(200,-20,-.03)","(60,-90,-.03),(200,-90,-.03)").replace("(.04,.075,.018,1)","(.05,.05,.052,1)"))
sc.cycles.samples=20
for i,(y0,b0) in enumerate((((131,1.5,1.7),(112,-13,3.0)),((101,2.5,1.7),(110,-12,3.4)))): q.location=y0;q.rotation_euler=(Vector(b0)-q.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='/tmp/x/kose%d.jpg'%i;bpy.ops.render.render(write_still=True)
