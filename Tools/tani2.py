import os, unreal
out=[]
eal=unreal.EditorAssetLibrary
mel=unreal.MaterialEditingLibrary
for path in eal.list_assets("/Game/_Project/Art/Materials/Greybox", recursive=True):
    a=eal.load_asset(path)
    if isinstance(a, unreal.MaterialInstanceConstant):
        par=a.get_editor_property("parent")
        out.append("%s parent=%s" % (a.get_name(), par.get_path_name() if par else None))
        try: out.append("   vec names=%s" % mel.get_vector_parameter_names(par))
        except Exception as e: out.append("   vec names ? %s" % e)
        for n in ("Color","Strength"):
            try: out.append("   %s vec=%s" % (n, mel.get_material_instance_vector_parameter_value(a, n)))
            except Exception as e: out.append("   %s ? %s" % (n,e))
        try: out.append("   Strength=%s" % mel.get_material_instance_scalar_parameter_value(a, "Strength"))
        except Exception: pass
    elif isinstance(a, unreal.Material):
        out.append("%s MATERIAL expr=%d" % (a.get_name(), mel.get_num_material_expressions(a)))
base=unreal.load_asset("/Engine/BasicShapes/BasicShapeMaterial")
out.append("BasicShapeMaterial class=%s vec=%s" % (base.get_class().get_name(), mel.get_vector_parameter_names(base)))
open(os.path.join(unreal.Paths.project_dir(),"TaniLog.txt"),"w",encoding="utf-8").write("\n".join(out)+"\n")
