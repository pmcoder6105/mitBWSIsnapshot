Questions, feedback, suggestions, found a bug? Want to request custom assets? Contact me:
Email:			lukebox@hailgames.net 
Discord:		Lukebox#8482


Customizable characters

- Items are loaded and equipped based on item IDs, the item prefabs can be found under Source files\Resources\CustomizableCharacters\Equipment
- Use the NpcCharacter prefab to set up an NPC. Change the values in the inspector to customize the NPC's look and add item IDs in the equipment list. The items will be loaded automatically when the game starts
- Use the PlayerCharacter prefab if you wish to control equipped items from your own scripts, e.g. an inventory system. Add a reference to the BaseCharacter script and call functions to equip and unequip items.
- To animate the characters, add your Animation Controller to the player or npc script "Animation Controller" slot in the inspector
If you don't know how to work with Animators, see these tutorials: https://www.youtube.com/watch?v=JeZkctmoBPw https://www.youtube.com/watch?v=b0O2CRSdiOA


PlayerCharacter Functions:
	SaveItems
		Saves the items the player is currently wearing
	LoadItems
		Equips loaded items

CharacterBase Functions:
	EquipItem(int itemId)
		Load and equip an item. If an item is already equipped in this slot, it will be automatically unequipped.

	UnequipSlot(Item.EquipmentSlots slot)
		Unequip an item in this item slot

	UnequipAll() 
		Unequips all items

	ChangeGender, ChangeBeardstyle, ChangeEyebrowstyle, ChangeHairstyle (int)

	ChangeSkinColor, ChangeHairColor (Color)
		
	SetupBody()
		Load body parts, hair, beard, eyebrows. It is automatically called after equipping or unequipping an item




Body part IDs
1 Legs
2 Feet
3 Torso
5 Hands
6 Head 2
7 Head 3
8 Head 4
9 Head 5
10 Head 2 (old)
11 Head 3 (old)
12 Head 4 (old)
13 Head 5 (old)
14 Child head

New in update 1.6:

15 Head 6
16 Head 7
17 Head 8
18 Head 9



Item IDs:

ID	Name

1 Bronze plate body 1
2 Bronze plate legs 1
3 Bronze plate helmet 1
4 Bronze plate gloves 1 
5 Bronze plate boots 1 
6 Bronze broadsword
7 Bronze shield 1
8 Gamberson top
9 Gamberson bottom
10 Leather boots
11 Iron helmet 1
12 Iron helmet 2
13 Leather body
14 Leather legs
15 Prospector shirt
16 Prospector pants
17 Prospector helmet
18 Pickaxe
19 Halberd
20 Spear
21 Bow
22 Bronze plate helmet 2
23 Bronze plate body 2
24 Bronze plate legs 2
25 Bronze plate gloves 2
26 Bronze plate boots 2
27 Leather gloves
28 Peasant shirt 2
29 Peasant pants 2
30 Quiver
31 Tabard top
32 Tabard bottom
33 Tabard boots
34 Black robe top
35 Black robe bottom
36 Black robe hood
37 Peasant shirt 3
38 Peasant pants 3
39 Leather boots
40 Assassin hood
41 Assassin body
42 Assassin legs
43 Assassin gloves
44 Assassin boots
45 Peasant shirt 1
46 Peasant pants 1
47 Monk robe top
48 Monk robe bottom
49 Prospector boots
50 Iron plate body 1
51 Iron plate legs 1
52 Iron plate helmet 1
53 Iron plate gloves 1 
54 Iron plate boots 1 
55 Steel plate body 1
56 Steel plate legs 1
57 Steel plate helmet 1
58 Steel plate gloves 1 
59 Steel plate boots 1 
60 Peasant shirt 1
61 Peasant shirt 2
62 Monk robe hood
63 Peasant shirt 5
64 Peasant pants 5
65 Cape
66 Simple cape
67 Magic orb staff
68 White magic staff
69 Crossbow
70 Bronze dagger
71 Bronze Halberd
72 Bow
73 Bone bow
74 Buckler shield
75 Square shield
76 Bronze light plate armor body
77 Bronze light plate armor legs 
78 Fur body top
79 Fur body bottom
80 Elven armor body
81 Elven armor bottom
82 Elven helmet
83 Elven shield
84 Robe 2 top
85 Robe 2 bottom
86 Black hood
87 Robe 3 top
88 Robe 3 bottom
89 Robe 4 top
90 Robe 4 bottom
91 White hood
92 Robe 5 top
93 Robe 5 bottom
94 Wizard hat
95 Elven quiver
96 Womens' dress 1
97 Womens' dress 2
98 Womens' dress 3
99 Womens' dress 4
100 Womens' dress 5
101 Womens' dress 6
102 Womens' dress 7
103 Womens' dress 8
104 Womens' shoes
105 Leather robe top
106 Leather robe bottom
107 Leather robe hood
108 Leather robe boots
109 Leather robe gloves
110 Iron plate helmet 2
111 Iron plate body 2
112 Iron plate legs 2
113 Iron plate gloves 2
114 Iron plate boots 2
115 Steel plate helmet 2
116 Steel plate body 2
117 Steel plate legs 2
118 Steel plate gloves 2
119 Steel plate boots 2
120 Iron shield
121 Steel shield
122 Iron Dagger
123 Steel Dagger
124 Iron Halberd
125 Steel Halberd
126 Iron light plate armor body
127 Iron light plate armor legs
128 Steel light plate armor body
129 Steel light plate armor legs
130 Bronze helmet 1
131 Bronze helmet 2
132 Steel helmet 1
133 Steel helmet 2
134 Iron broadsword
135 Steel broadsword
136 Bronze axe
137 Iron axe
138 Steel axe
139 Broom
140 Bronze hammer
141 Iron hammer
142 Steel hammer
143 Bronze pitchfork
144 Iron pitchfork
145 Steel pitchfork
146 Bronze scythe
147 Iron scythe
148 Steel scythe
149 Bronze sickle
150 Iron sickle
151 Steel sickle
152 Wooden staff
153 Cape with hood

New in update 1.1
154 Samurai 1 body
155 Samurai 1 legs
156 Samurai 2 body
157 Samurai 2 legs
158 Samurai helmet 1
159 Samurai helmet 2
160 Samurai helmet 3
161 Samurai helmet 4
162 Samurai sword
163 Samurai sandals
164 Samurai 2 body
165 Samurai 2 legs

New in update 1.2

166 Peasant rags shirt
167 Peasant rags pants
168 Peasant tunic top 1
169 Peasant tunic bottom 1
170 Peasant tunic top 2
171 Peasant tunic bottom 2
172 Peasant tunic top 3
173 Peasant tunic bottom 3
174 Peasant tunic top 4
175 Peasant tunic bottom 4

New in update 1.3

176 Roman armor 1 top
177 Roman armor 1 bottom
178 Roman helmet 1
179 Roman armor 2 top
180 Roman armor 2 bottom
181 Roman helmet 2
182 Roman helmet 3
183 Roman sandals
184 Gladiator helmet
185 Roman shield
186 Roman robe top
187 Roman robe bottom
188 Leaf crown
189 Shirtless top

New in update 1.5
190 Gold amulet (Red)
191 Gold amulet (Blue)
192 Gold amulet (Green)
193 Gold amulet (Purple)
194 Gold amulet (White)
195 Silver amulet (Red)
196 Silver amulet (Blue)
197 Silver amulet (Green)
198 Silver amulet (Purple)
199 Silver amulet (White)
200 Copper amulet
201 Iron amulet
202 Steel amulet
203 Blue metal amulet
204 Backpack
205 Party hat
206 Face mask
207 Blue pearl earrings
208 White pearl earrings
209 Tophat
210 Hoop earrings