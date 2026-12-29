using System.Collections;
using System.Collections.Generic;
using UnityEngine;

namespace RPGCharacters {
    public class DemoItemEquipper : MonoBehaviour {

        public PlayerCharacter selectedCharacter;

        // Use this for initialization
        void Start() {
            selectedCharacter.EquipItem(45);
            selectedCharacter.EquipItem(46);
            selectedCharacter.EquipItem(10);
            selectedCharacter.EquipItem(70);
            selectedCharacter.EquipItem(74);
            selectedCharacter.ChangeHairstyle(8);
            selectedCharacter.ChangeBeardstyle(3);


            selectedCharacter.LoadItems();
        }
        public List<Color> skinColors = new List<Color>();
        public List<Color> hairColors = new List<Color>();
        public List<Color> eyeColors = new List<Color>();
        public List<Color> mouthColors = new List<Color>();
        public Texture2D tex_white;
        public List<int> itemList = new List<int>();
        Vector2 scrollView;
        public int itemsCount = 205;
        private void OnGUI() {

            
            scrollView = GUI.BeginScrollView(new Rect(5, 5, 110, Screen.height - 10), scrollView, new Rect(0, 0, 90, 100 + itemsCount * 65));
            int counter = 1;
            for (int i = 1; i <= itemsCount; i++) {
                if (GUI.Button(new Rect(5, counter * 65, 64, 64), "")) {
                    selectedCharacter.EquipItem(i);
                    selectedCharacter.SaveItems();
                }
                if (IconLoader.GetInstance().GetIcon(i) != null) {
                    GUI.DrawTexture(new Rect(5, counter * 65, 64, 64), IconLoader.GetInstance().GetIcon(i));
                    GUI.Label(new Rect(5, counter * 65, 64, 64), "" + i);
                } else {
                    Debug.Log("null " + i);
                }

                counter++;
            }
            GUI.EndScrollView();



            if (GUI.Button(new Rect(150, Screen.height - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 100, 70, 32), "Male")) {
                selectedCharacter.isChild = false;
                selectedCharacter.ChangeGender(0);
            }
            if (GUI.Button(new Rect(150 + 70, Screen.height - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 100, 70, 32), "Female")) {
                selectedCharacter.isChild = false;
                selectedCharacter.ChangeGender(1);
            }
            if (GUI.Button(new Rect(150+70+70, Screen.height - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 100, 70, 32), "Boy")) {
                selectedCharacter.isChild = true;
                selectedCharacter.ChangeGender(0);
            }
            if (GUI.Button(new Rect(150 + 70+70+70, Screen.height - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 100, 70, 32), "Girl")) {
                selectedCharacter.isChild = true;
                selectedCharacter.ChangeGender(1);
            }

            GUI.Label(new Rect(150, Screen.height - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 8 - 20, 200, 25), "Eyebrows");
            for (int i = 0; i <= 8; i++) {
                if (GUI.Button(new Rect(150 + i * 25, Screen.height - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 8, 25, 25), "" + i)) {
                    selectedCharacter.ChangeEyebrowstyle(i);
                }
            }

            GUI.Label(new Rect(150, Screen.height - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 8-20, 200, 25), "Mouth colors:");
            counter = 0;
            for (int i = 0; i < skinColors.Count; i++) {
                GUI.color = skinColors[i];
                if (GUI.Button(new Rect(150 + i * 25, Screen.height - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 8, 25, 25), "" + i)) {
                    selectedCharacter.ChangeMouthColor(skinColors[i]);
                }
                GUI.color = Color.white;
                counter++;
            }
            for (int i = 0; i < mouthColors.Count; i++) {
                GUI.color = mouthColors[i];
                if (GUI.Button(new Rect(150 +  counter * 25, Screen.height - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 44 - 8, 25, 25), "" + counter)) {
                    selectedCharacter.ChangeMouthColor(mouthColors[i]);
                }
                GUI.color = Color.white;
                counter++;
            }



            GUI.Label(new Rect(150, Screen.height - 44 - 44 - 44 - 44 - 44 - 44 -44  - 8, 200, 25), "Face:");
            counter = 0;
            foreach (int i in new List<int>() {6,7,8,9, 10, 11, 12, 13, /*14 = child face*/ 15,16,17,18}) {
                if (GUI.Button(new Rect(150 + counter * 25, Screen.height - 32 - 44 - 44 - 44 - 44 - 44 - 44, 25, 25), "" + i)) {
                    selectedCharacter.ChangeHeadstyle(i);
                }
                counter++;
            }

            GUI.Label(new Rect(150, Screen.height - 44 - 44 - 44 - 44 - 44 - 8, 200, 25), "Eye colors:");
            for (int i = 0; i < eyeColors.Count; i++) {
                GUI.color = eyeColors[i];
                if (GUI.Button(new Rect(150 + i * 25, Screen.height - 32 - 44 - 44 - 44 - 44, 25, 25), "" + i)) {
                    selectedCharacter.ChangeEyeColor(eyeColors[i]);
                }
                GUI.color = Color.white;
            }
            GUI.Label(new Rect(150, Screen.height - 44 - 44 - 44 - 44 - 8, 200, 25), "Hair colors:");
            for (int i = 0; i < hairColors.Count; i++) {
                GUI.color = hairColors[i];
                if (GUI.Button(new Rect(150 + i * 25, Screen.height - 32 - 44 - 44 - 44, 25, 25), "" + i)) {
                    selectedCharacter.ChangeHairColor(hairColors[i]);
                }
                GUI.color = Color.white;
            }
            GUI.Label(new Rect(150, Screen.height - 44 - 44 - 44 - 8, 200, 25), "Skin colors:");
            for (int i = 0; i < skinColors.Count; i++) {
                GUI.color = skinColors[i];
                if (GUI.Button(new Rect(150 + i * 25, Screen.height - 32 - 44 - 44, 25, 25), "" + i)) {
                    selectedCharacter.ChangeSkinColor(skinColors[i]);
                }
                GUI.color = Color.white;
            }
            GUI.Label(new Rect(150, Screen.height - 44 - 44 - 8, 200, 25), "Beardstyles:");
            for (int i = 0; i <= 10; i++) {
                if (GUI.Button(new Rect(150 + i * 25 - 25, Screen.height - 32 - 44, 25, 25), "" + i)) {
                    selectedCharacter.ChangeBeardstyle(i);
                }
            }
            GUI.Label(new Rect(150, Screen.height - 44, 200 - 8, 25), "Hairstyles:");
            for (int i = 0; i <= 16; i++) {
                if (GUI.Button(new Rect(150 + i * 25 - 25, Screen.height - 22, 25, 25), "" + i)) {
                    selectedCharacter.ChangeHairstyle(i);
                }
            }

            if (selectedCharacter != null) {
                float buttonSize = Screen.height * 0.1f;
                float startY = Screen.height * 0.2f;
                DrawEquipmentSlot(selectedCharacter.GetEquipmentSlot(Item.EquipmentSlots.head), Screen.width - Screen.width * 0.20f, startY + buttonSize * 0, buttonSize);
                DrawEquipmentSlot(selectedCharacter.GetEquipmentSlot(Item.EquipmentSlots.neck), Screen.width - Screen.width * 0.20f, startY + buttonSize * 1, buttonSize);
                DrawEquipmentSlot(selectedCharacter.GetEquipmentSlot(Item.EquipmentSlots.back), Screen.width - Screen.width * 0.20f + buttonSize, startY + buttonSize * 1, buttonSize);
                DrawEquipmentSlot(selectedCharacter.GetEquipmentSlot(Item.EquipmentSlots.accessory), Screen.width - Screen.width * 0.20f - buttonSize, startY + buttonSize * 1, buttonSize);
                DrawEquipmentSlot(selectedCharacter.GetEquipmentSlot(Item.EquipmentSlots.body), Screen.width - Screen.width * 0.20f, startY + buttonSize * 2, buttonSize);
                DrawEquipmentSlot(selectedCharacter.GetEquipmentSlot(Item.EquipmentSlots.mainhand), Screen.width - Screen.width * 0.2f - buttonSize, startY + buttonSize * 2, buttonSize);
                DrawEquipmentSlot(selectedCharacter.GetEquipmentSlot(Item.EquipmentSlots.offhand), Screen.width - Screen.width * 0.2f + buttonSize, startY + buttonSize * 2, buttonSize);

                DrawEquipmentSlot(selectedCharacter.GetEquipmentSlot(Item.EquipmentSlots.hands), Screen.width - Screen.width * 0.2f - buttonSize, startY + buttonSize * 3, buttonSize);
                DrawEquipmentSlot(selectedCharacter.GetEquipmentSlot(Item.EquipmentSlots.legs), Screen.width - Screen.width * 0.2f, startY + buttonSize * 3, buttonSize);

                DrawEquipmentSlot(selectedCharacter.GetEquipmentSlot(Item.EquipmentSlots.feet), Screen.width - Screen.width * 0.2f, startY + buttonSize * 4, buttonSize);
            }
        }
        void DrawEquipmentSlot(CharacterBase.EquipmentSlot s, float x, float y, float size) {
            if (s.inUse) {
                if (GUI.Button(new Rect(x, y, size, size), "")) {
                    selectedCharacter.UnequipSlot(s.slot);
                    selectedCharacter.SaveItems();
                }
                GUI.DrawTexture(new Rect(x, y, size, size), IconLoader.GetInstance().GetIcon(s.itemId));
                GUI.Label(new Rect(x, y, size, size), "" + s.itemId);
            } else {
                GUI.Box(new Rect(x, y, size, size), "" + s.slot.ToString());
            }
        }
    }

}