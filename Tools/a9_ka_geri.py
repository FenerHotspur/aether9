# Kokpit kaplamasını eski hâline döndürür (yalnız ebeveyn malzeme değişir).
GERI=True
import unreal
exec(open(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())+'Tools/a9_ka_kur.py',encoding='utf-8').read())
