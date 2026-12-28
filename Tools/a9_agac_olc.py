# İnce ağaçların köşeleri: dal yola sarkıyor mu diye ölçmek için -> Saved/A9_AgacNokta.json     (hiçbir varlık değişmez)
import unreal,json
P=unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir());O={}
for a in('Elm09','Elm10','Maple10','Maple11','Mese0','Mese1'):
    o=unreal.EditorAssetLibrary.load_asset('/Game/Florida/Bitki/SM_FLD_'+a);O[a]=[[round(v.x),round(v.y),round(v.z)] for v in unreal.A9PlantField.points(o,6000)] if o else None
json.dump(O,open(P+'Saved/A9_AgacNokta.json','w'));unreal.SystemLibrary.quit_editor()
