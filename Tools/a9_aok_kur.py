# İş kuyruğu "aok" adını a9_<ad>_kur.py olarak çağırır; asıl betik a9_ao_kadro_kur.py'dir. (Bu dosya yokken kuyruk sessizce "KURULDU" yazıyordu.)
import unreal
_k=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());exec(open(_k+'Tools/a9_ao_kadro_kur.py',encoding='utf-8').read())
