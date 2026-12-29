using System;
using System.Collections;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace RPGCharacters
{
    public class CharacterBase : MonoBehaviour
    {


        public int gender;
        public int hairStyle;
        public int headStyle = 4;
        public int beardStyle;
        public int eyebrowStyle;

        public bool isChild;

        public Color skinColor;
        public Color eyeColor;
        public Color hairColor;
        public Color mouthColor;


        public enum ItemType
        {
            Equipment,
            Hair,
            Beard,
            BodyParts,
            Eyebrow
        }

        [System.Serializable]
        public class EquipmentSlot
        {
            public Item item;
            public Item.EquipmentSlots slot;
            public Transform container;
            public GameObject instancedObject;
            public GameObject activeObject; // male or female variation
            public bool inUse;
            public int itemId;
        }


        public ArmatureScript armature;
        public List<EquipmentSlot> equipmentSlots = new List<EquipmentSlot>();

        private List<GameObject> bodyParts = new List<GameObject>();
        public bool loadAllItemsMode;
        [System.Serializable]
        public class Armature
        {
            public int type;
            public SkinnedMeshRenderer referenceMesh;
            public GameObject armature;
        }
        public List<Armature> armatures = new List<Armature>();
        public Animator animator;
        [Header("AnimatorController you want to use for this character")]
        public RuntimeAnimatorController animatorController;
        private Transform container; // to hold all loaded items

        public Item EquipItem(int itemId) { // use this to equip items
            Item i = LoadItem(itemId);
            if (loadAllItemsMode == false)
                SetupBody();
            return i;
        }

        public void UnequipItem(int itemId) {
            foreach (EquipmentSlot s in equipmentSlots) {
                if (s.itemId == itemId) {
                    UnequipSlot(s.slot);
                }
            }
        }
        public void UnequipItem(Item item) {
            UnequipSlot(item.equipmentSlot);
        }
        public bool HasItemEquipped(int itemId) {
            foreach (EquipmentSlot s in equipmentSlots) {
                if (s.itemId == itemId) {
                    return true;
                }
            }
            return false;
        }


        public void UnequipSlot(Item.EquipmentSlots slot) {
            UnloadSlot(slot);
            SetupBody();
        }
        public void UnequipAll() {
            foreach (EquipmentSlot s in equipmentSlots) {
                if (s.inUse) {
                    GameObject.Destroy(s.instancedObject);
                }
                s.inUse = false;
            }
            if (loadAllItemsMode == false)
                SetupBody();
        }
        public void ChangeHeadstyle(int id) {
            headStyle = id;
            SetupBody();
        }
        public void ChangeHairstyle(int id) {
            hairStyle = id;
            SetupBody();
        }
        public void ChangeEyebrowstyle(int id) {
            eyebrowStyle = id;
            SetupBody();
        }
        public void ChangeBeardstyle(int id) {
            beardStyle = id;
            SetupBody();
        }
        public void ChangeGender(int id) {
            gender = id;
            SetupArmature();
            UnequipAll();
            SetupBody();
            /*
            if (isChild)
                armature.anim.avatar = armature.avatar_child;
            else if (gender == 0)
                armature.anim.avatar = armature.avatar_m;
            else
                armature.anim.avatar = armature.avatar_f;*/


        }
        public void ChangeSkinColor(Color c) {
            skinColor = c;
            SetupBody();
            foreach (EquipmentSlot slot in equipmentSlots) {
                if (slot.inUse) {
                    SetItemColor(slot.activeObject);
                }
            }
        }
        public void ChangeHairColor(Color c) {
            hairColor = c;
            SetupBody();
        }
        public void ChangeMouthColor(Color c) {
            mouthColor = c;
            SetupBody();
        }
        public void ChangeEyeColor(Color c) {
            eyeColor = c;
            SetupBody();
        }


        public void ClearBody() {
            foreach (GameObject g in bodyParts) {
                GameObject.Destroy(g);
            }
        }

        void UnloadSlot(Item.EquipmentSlots slot) {
            if (GetEquipmentSlot(slot).inUse) {
                GetEquipmentSlot(slot).inUse = false;
                GameObject.Destroy(GetEquipmentSlot(slot).instancedObject);
            }
        }

        public EquipmentSlot GetEquipmentSlot(Item.EquipmentSlots slot) {
            foreach (EquipmentSlot e in equipmentSlots) {
                if (e.slot == slot) {
                    return e;
                }
            }
            return null;
        }


        public Item LoadItem(int itemId) {
            return LoadItem(itemId, ItemType.Equipment);
        }
        public Item LoadItem(int itemId, ItemType itemType) {
            // try {
            if (itemId == 0) {
                return null;
            }

            GameObject loadedItem = null;
            object loadedObject = Resources.Load("CustomizableCharacters/" + itemType.ToString() + "/" + itemId, typeof(GameObject));
            if (loadedObject == null) {
                Debug.LogError(gameObject.name + " Failed to load " + itemType.ToString() + " item " + itemId + ". Make sure you are using the correct item ID!");
                return null;
            }
            loadedItem = GameObject.Instantiate((GameObject)loadedObject) as GameObject;

            Item item = loadedItem.GetComponent<Item>();

            foreach (EquipmentSlot s in equipmentSlots) {
                if (s.item != null && s.inUse && s.item.slotsToHide.Contains(item.equipmentSlot)) {
                    UnequipSlot(s.slot);
                }
            }

            EquipmentSlot slot = GetEquipmentSlot(item.equipmentSlot);
            GameObject itemObject = null;
            item.male.SetActive(false);
            item.female.SetActive(false);

            if (gender == 0) {
                itemObject = item.male;
                GameObject.Destroy(item.female); // not needed -> destroy
            } else {
                itemObject = item.female;
                GameObject.Destroy(item.male); // not needed -> destroy
            }
            itemObject.SetActive(true);
            loadedItem.name =
                (gender == 0 ? "M" : "F") + " " +
                (item.equipmentSlot == Item.EquipmentSlots.none ? "BodyPart" : item.equipmentSlot.ToString()) + " "
                + itemId; // give the gameobject a more descriptive name
            itemObject.transform.localPosition = Vector3.zero;
            itemObject.transform.localScale = new Vector3(1, 1, 1);
            itemObject.transform.localRotation = Quaternion.identity;


            if (item.skinned) {

                // Debug.Log("item " + itemId);
                SkinnedMeshRenderer skinnedRenderer = itemObject.GetComponentInChildren<SkinnedMeshRenderer>();
                if (skinnedRenderer == null) return null;
                skinnedRenderer.bones = GetReferenceMesh().bones;
                //skinnedRenderer.updateWhenOffscreen = true;

                skinnedRenderer.transform.localPosition = Vector3.zero;
                skinnedRenderer.transform.localScale = new Vector3(1, 1, 1);
                skinnedRenderer.transform.localRotation = Quaternion.identity;
                if (item.equipmentSlot == Item.EquipmentSlots.body) skinnedRenderer.localBounds = new Bounds() { center = new Vector3(0, 1.3f, 0), extents = new Vector3(0.4f, 0.4f, 0.4f) };
                else if (item.equipmentSlot == Item.EquipmentSlots.legs) skinnedRenderer.localBounds = new Bounds() { center = new Vector3(0, 0.5f, 0), extents = new Vector3(0.5f, 0.5f, 0.5f) };
                else if (item.equipmentSlot == Item.EquipmentSlots.head || item.equipmentSlot == Item.EquipmentSlots.hair || item.equipmentSlot == Item.EquipmentSlots.eyebrow || item.equipmentSlot == Item.EquipmentSlots.beard) skinnedRenderer.localBounds = new Bounds() { center = new Vector3(0, 1.6f, 0), extents = new Vector3(0.2f, 0.2f, 0.2f) };
                else if (item.equipmentSlot == Item.EquipmentSlots.feet) skinnedRenderer.localBounds = new Bounds() { center = new Vector3(0, 0f, 0), extents = new Vector3(0.3f, 0.3f, 0.3f) };
                else if (item.equipmentSlot == Item.EquipmentSlots.offhand) skinnedRenderer.localBounds = new Bounds() { center = new Vector3(0, 0.75f, -0.25f), extents = new Vector3(0.5f, 0.5f, 0.5f) };
                else if (item.equipmentSlot == Item.EquipmentSlots.mainhand) skinnedRenderer.localBounds = new Bounds() { center = new Vector3(0, 0.75f, 0.25f), extents = new Vector3(0.5f, 0.5f, 0.5f) };
                else if (item.equipmentSlot == Item.EquipmentSlots.hands) skinnedRenderer.localBounds = new Bounds() { center = new Vector3(0, 1f, 0), extents = new Vector3(0.4f, 0.4f, 0.4f) };
                else skinnedRenderer.localBounds = new Bounds() { center = new Vector3(0, 1f, 0), extents = new Vector3(1f, 1f, 1f) };
                /*skinnedRenderer.localBounds = new Bounds() { center = new Vector3(0, 1.3f,0), extents = new Vector3(0.4f, 0.4f, 0.4f) };*/
                item.transform.SetParent(container);


                foreach (Transform t in skinnedRenderer.GetComponentsInParent<Transform>()[1].GetComponentInChildren<Transform>()) { // destroy unnecessary gameobjects
                    if (t.GetComponent<SkinnedMeshRenderer>() == null) {
                        GameObject.Destroy(t.gameObject);
                    }
                }

            } else {
                item.transform.SetParent(slot.container);
            }


            loadedItem.transform.localPosition = Vector3.zero;
            loadedItem.transform.localScale = new Vector3(1, 1, 1);
            loadedItem.transform.localRotation = Quaternion.identity;


            foreach (Item.EquipmentSlots s in item.slotsToHide) {
                UnequipSlot(s);
            }
            if (slot != null) {
                if (slot.inUse) { // replace current item, if you need to remove stats of the previous item, do it here (e.g. character health, damage)

                    if (loadAllItemsMode == false)
                        GameObject.Destroy(slot.instancedObject);
                }
                slot.item = item;
                slot.itemId = itemId;
                slot.inUse = true;
                slot.instancedObject = loadedItem;
                slot.activeObject = itemObject.gameObject;
            }

            if (itemType == ItemType.BodyParts) {
                bodyParts.Add(loadedItem);
            }
            GetReferenceMesh().enabled = false;
            if (loadAllItemsMode == false)
                SetItemColor(itemObject.gameObject);
            return item;
        }

        void SetItemColor(GameObject itemObject) {
            ColorChanger colorChanger = itemObject.GetComponent<ColorChanger>();
            if (colorChanger != null) {
                foreach (ColorChanger.Changer c in colorChanger.changers) {
                    Renderer r = c.rend;
                    Material m = r.materials[c.materialIndex];
                    if (c.type == ColorChanger.Type.Skin) {
                        m.color = skinColor;
                    } else if (c.type == ColorChanger.Type.Hair) {
                        m.color = hairColor;
                    } else if (c.type == ColorChanger.Type.Mouth) {
                        m.color = mouthColor;
                    } else if (c.type == ColorChanger.Type.Eyes) {
                        m.color = eyeColor;
                    }
                }
            }
        }



        public void SetupBody() { // load body parts, hair, beard, eyebrows
            ClearBody();

            if (GetEquipmentSlot(Item.EquipmentSlots.head).inUse) {
                if (GetEquipmentSlot(Item.EquipmentSlots.head).item.showHead) {
                    if (isChild) {
                        LoadItem(14, ItemType.BodyParts); // head 
                    } else {
                        LoadItem(headStyle, ItemType.BodyParts); // head 
                    }
                }
                if (GetEquipmentSlot(Item.EquipmentSlots.head).item.showHair && hairStyle != 0) {
                    LoadItem(hairStyle, ItemType.Hair);
                } else {
                    UnloadSlot(Item.EquipmentSlots.hair);
                }
                if (GetEquipmentSlot(Item.EquipmentSlots.head).item.showEyebrow && eyebrowStyle != 0) {
                    LoadItem(eyebrowStyle, ItemType.Eyebrow);
                } else {
                    UnloadSlot(Item.EquipmentSlots.eyebrow);
                }
                if (gender == 0 && isChild == false) {
                    if (GetEquipmentSlot(Item.EquipmentSlots.head).item.showBeard && beardStyle != 0) {
                        LoadItem(beardStyle, ItemType.Beard);
                    } else {
                        UnloadSlot(Item.EquipmentSlots.beard);
                    }
                } else {
                    UnloadSlot(Item.EquipmentSlots.beard);
                }
            } else {
                if (isChild) {
                    LoadItem(14, ItemType.BodyParts); // head 
                } else {
                    LoadItem(headStyle, ItemType.BodyParts); // head 
                }
                if (hairStyle != 0) {
                    LoadItem(hairStyle, ItemType.Hair);
                } else {
                    UnloadSlot(Item.EquipmentSlots.hair);
                }
                if (eyebrowStyle != 0) {
                    LoadItem(eyebrowStyle, ItemType.Eyebrow);
                } else {
                    UnloadSlot(Item.EquipmentSlots.eyebrow);
                }
                if (gender == 0 && beardStyle != 0 && isChild == false) {
                    LoadItem(beardStyle, ItemType.Beard);
                } else {
                    UnloadSlot(Item.EquipmentSlots.beard);
                }
            }


            if (GetEquipmentSlot(Item.EquipmentSlots.body).inUse == false) {
                LoadItem(3, ItemType.BodyParts); // torso 
                //LoadItem(45);
            }
            if (GetEquipmentSlot(Item.EquipmentSlots.hands).inUse == false) {
                bool hide = false;
                foreach (EquipmentSlot s in equipmentSlots) {
                    if (s.item != null && s.inUse && s.item.slotsToHide.Contains(Item.EquipmentSlots.hands)) {
                        hide = true;
                        break;
                    }
                }
                if (hide == false) {
                    LoadItem(5, ItemType.BodyParts); // hands
                }
            }
            if (GetEquipmentSlot(Item.EquipmentSlots.legs).inUse == false) {
                bool hideLegs = false;
                foreach (EquipmentSlot s in equipmentSlots) {
                    if (s.item != null && s.inUse && s.item.slotsToHide.Contains(Item.EquipmentSlots.legs)) {
                        hideLegs = true;
                        break;
                    }
                }
                if (hideLegs == false) {
                    LoadItem(1, ItemType.BodyParts); // legs
                }
            }
            if (GetEquipmentSlot(Item.EquipmentSlots.feet).inUse == false) {
                bool hide = false;
                foreach (EquipmentSlot s in equipmentSlots) {
                    if (s.item != null && s.inUse && s.item.slotsToHide.Contains(Item.EquipmentSlots.feet)) {
                        hide = true;
                        break;
                    }
                }
                if (hide == false) {
                    LoadItem(2, ItemType.BodyParts); // feet
                }
            }
        }
        public SkinnedMeshRenderer GetReferenceMesh() {
            return armatures.SingleOrDefault(s => s.type == 0).referenceMesh;
        }
        public void Awake() {
            if (container == null) {
                container = new GameObject("SkinnedItems").transform;
                container.SetParent(transform);
                container.localPosition = Vector3.zero;
            }
            SetupArmature();
            SetupSlots();
            SetupBody();

        }
        public void SetupArmature() {
            foreach (Armature a in armatures) {
                GameObject.Destroy(a.armature);
            }
            armatures.Clear();
            armature = null;
            if (armatures.Count == 0) {
                int counter = 0;
                foreach (GameObject p in Resources.LoadAll<GameObject>("CustomizableCharacters/Armatures/")) {
                    GameObject g = GameObject.Instantiate(p, transform);
                    ArmatureScript armatureScript = g.GetComponent<ArmatureScript>();
                    armatureScript.anim = g.GetComponent<Animator>();

                    if (isChild && gender == 0)
                        armatureScript.anim.avatar = armatureScript.avatar_child_m;
                    else if (isChild && gender == 1)
                        armatureScript.anim.avatar = armatureScript.avatar_child_f;
                    else if (gender == 0)
                        armatureScript.anim.avatar = armatureScript.avatar_m;
                    else
                        armatureScript.anim.avatar = armatureScript.avatar_f;

                    armatures.Add(new Armature() { type = counter, armature = g, referenceMesh = g.GetComponentInChildren<SkinnedMeshRenderer>() });
                    counter++;
                    if (isChild) {
                        transform.localScale = new Vector3(0.65f, 0.65f, 0.65f);
                        g.transform.FindDeepChild("Head").transform.localScale = new Vector3(1.3f, 1.3f, 1.3f);
                        g.transform.FindDeepChild("Arm.L").transform.localScale = new Vector3(0.85f, 1f, 0.85f);
                        g.transform.FindDeepChild("Arm.R").transform.localScale = new Vector3(0.85f, 1f, 0.85f);

                        g.transform.FindDeepChild("Chest").transform.localScale = new Vector3(1, 1f, 0.8f);
                        g.transform.FindDeepChild("Neck").transform.localScale = new Vector3(1, 1f, 1.2f);
                        g.transform.FindDeepChild("Shoulder.R").transform.localScale = new Vector3(1.2f, 1f, 1f);
                        g.transform.FindDeepChild("Shoulder.L").transform.localScale = new Vector3(1.2f, 1f, 1f);
                    } else {
                        transform.localScale = new Vector3(1, 1, 1);
                        g.transform.FindDeepChild("Head").transform.localScale = new Vector3(1, 1, 1);
                        g.transform.FindDeepChild("Arm.L").transform.localScale = new Vector3(1, 1f, 1);
                        g.transform.FindDeepChild("Arm.R").transform.localScale = new Vector3(1, 1f, 1);

                        g.transform.FindDeepChild("Chest").transform.localScale = new Vector3(1, 1f, 1);
                        g.transform.FindDeepChild("Neck").transform.localScale = new Vector3(1, 1f, 1);
                        g.transform.FindDeepChild("Shoulder.R").transform.localScale = new Vector3(1, 1f, 1f);
                        g.transform.FindDeepChild("Shoulder.L").transform.localScale = new Vector3(1, 1f, 1f);
                    }
                    g.SetActive(false);
                }
            }

            foreach (Armature a in armatures) {
                a.armature.SetActive(false);
            }
            armature = armatures.SingleOrDefault(s => s.type == 0).armature.GetComponent<ArmatureScript>();
            armature.gameObject.SetActive(true);
            animator = armature.GetComponent<Animator>();
            if (animatorController != null)
                animator.runtimeAnimatorController = animatorController;

        }
        void SetupSlots() {
            equipmentSlots.Clear();
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.body });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.feet });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.hair, container = armature.transform.FindDeepChild("EQ_Head") });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.head, container = armature.transform.FindDeepChild("EQ_Head") });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.legs });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.mainhand, container = armature.transform.FindDeepChild("EQ_MainHand") });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.offhand, container = armature.transform.FindDeepChild("EQ_OffHand") });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.hands });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.beard });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.eyebrow });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.neck });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.accessory });
            equipmentSlots.Add(new EquipmentSlot() { slot = Item.EquipmentSlots.back, container = armature.transform.FindDeepChild("EQ_Back") });
        }

    }
}