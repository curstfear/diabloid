import json,glob
H='a/horror-monster-0/horror_monster_fbx/';Z='a/male-city-zombie-ready-for-use-in-game-engines/Male City Zombie/';W='a/greatsword-warriorwith-sword-rigged/Greatsword Warrior Rigged/Greatsword Warrior Rigged/';B='a/3d-dungeon-debris-skull-and-bones/dungeon_debris_-_skull_and_bones_2/dungeon_debris_-_skull_and_bones_2/'
A=[dict(src='moor/outfits/Male_Ranger.glb',out='b/ranger.npz',skip=['Icosphere'],tris=4000,smooth=2,ratios={'Male_Ranger_Feet_Boots':.45,'Male_Ranger_Arms_Bracer':.5,'Male_Ranger_Body_Belt_1':.6,'Male_Ranger_Body_Belt_2':.6,'Male_Ranger_Head_Hood':2,'Male_Ranger_Body':2,'Male_Ranger_Legs':2},images={'T_Ranger_BaseColor':'b/ranger.png','T_Regular_Male_Dark_BaseColor':'b/skin.png'}),
 dict(src=W+'FBX/Warrior.fbx',out='b/warrior.npz',skip=['Sword'],tris=4000,smooth=2),
 dict(src='a/monk/MONK_1.blend',out='b/monk.npz',tris=3000,images={'monk-tuc-body':'b/monk.png','monk-tuc-body-AO':'b/monk_ao.png','monk-tuc-body-norm512.png':'b/monk_n.png','monk-tuc-head':'b/monkh.png','hair-skin.png':'b/hair.png'})]
C=[dict(src=H+'Monster_Rigged_2chainFingers.fbx',out='b/horror.npz',tris=3900,weld=1e-4,smooth=2)]
D=[dict(src=Z+'InfectedCityMan.fbx',out='b/flayed.npz',tris=3400,smooth=2,weld=1e-4),
 dict(src='a/mobile-ready-zombie/Zombie/Zombie.blend',out='b/zombie.npz',smooth=2),
 dict(src='a/3d-horror-game-monster/Poses/Poses/Poses_Single.fbx',out='b/creep.npz',tris=5400,smooth=2)]
E=[dict(src=B+p,out=f'b/bn_{n}.npz',tris=t,smooth=2) for n,p,t in [('skull','export_obj_1/skull_1_001.obj',263),('long','export_obj_1/bones_1_004.obj',110),('arm','export_obj_2/arm_2_001.obj',270),('leg','export_obj_2/leg_2_001.obj',230),('pelvis','export_obj_2/pelvis_2_001.obj',200),('ribs','export_obj_2/ribcage_2_001.obj',600),('spine','export_obj_2/spine_2_001.obj',400)]]
E+=[dict(src='a/bucket-helmet/Bucket Helmet/Bucket Helmet.fbx',out='b/bucket.npz'),dict(src='a/helmet-1/untitled_0.blend',out='b/helm.npz',tris=420,smooth=2)]
for n,j in dict(A=A,C=C,D=D,E=E).items(): json.dump(j,open(f'b/j{n}.json','w'))
