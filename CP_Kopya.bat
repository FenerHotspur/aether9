@echo off
rem City Park'tan yalniz secilen modeller (lisans: yalniz Unreal; GitHub'a gitmez)
set "K=D:\Oyunlarim\CityParkDepo\Content\CityPark"
set "H=%~dp0Content\CityPark"
robocopy "%K%\Materials" "%H%\Materials" /E /NFL /NDL /NJH /NP >NUL
robocopy "%K%\Meshes\Flora\Bushs" "%H%\Meshes\Flora\Bushs" SM_Bush1_03.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Flora\Bushs" "%H%\Meshes\Flora\Bushs" SM_Bush2_02.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Flora\Bushs" "%H%\Meshes\Flora\Bushs" SM_Bush4_03.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Flora\Bushs" "%H%\Meshes\Flora\Bushs" SM_Bush5_01.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Flora\Trees" "%H%\Meshes\Flora\Trees" SM_Elm09.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Flora\Trees" "%H%\Meshes\Flora\Trees" SM_Elm10.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Flora\Trees" "%H%\Meshes\Flora\Trees" SM_Elm12.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Flora\Trees" "%H%\Meshes\Flora\Trees" SM_Maple10.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Flora\Trees" "%H%\Meshes\Flora\Trees" SM_Maple11.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Flora\Trees" "%H%\Meshes\Flora\Trees" SM_WeepingWillow01.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Props" "%H%\Meshes\Props" SM_Bench01_1.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Meshes\Props" "%H%\Meshes\Props" SM_LampPost01.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Flora\Bushs" "%H%\Textures\Flora\Bushs" T_Bush01_D.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Flora\Bushs" "%H%\Textures\Flora\Bushs" T_Bush02_D.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Flora\Bushs" "%H%\Textures\Flora\Bushs" T_Bush04_D.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Flora\Bushs" "%H%\Textures\Flora\Bushs" T_Bush05_D.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Flora\Trees" "%H%\Textures\Flora\Trees" T_ElmBranch01_D.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Flora\Trees" "%H%\Textures\Flora\Trees" T_MapleBranch01_D.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Flora\Trees" "%H%\Textures\Flora\Trees" T_TreeBark01_D.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Flora\Trees" "%H%\Textures\Flora\Trees" T_TreeBark02_D.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Flora\Trees" "%H%\Textures\Flora\Trees" T_WeepingWillowBranch_D.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Props" "%H%\Textures\Props" T_Bench01_D.* /NFL /NDL /NJH /NJS /NP >NUL
robocopy "%K%\Textures\Props" "%H%\Textures\Props" T_LampPost01_D.* /NFL /NDL /NJH /NJS /NP >NUL
exit /b 0
