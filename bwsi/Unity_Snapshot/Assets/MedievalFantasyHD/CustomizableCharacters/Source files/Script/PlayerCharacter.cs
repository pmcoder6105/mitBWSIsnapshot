using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using RPGCharacters;
public class PlayerCharacter :  CharacterBase{
    public void SaveItems() {
        string itemsList = "";
        foreach (EquipmentSlot e in equipmentSlots) {
            if (e.inUse
                && e.slot != Item.EquipmentSlots.beard
                && e.slot != Item.EquipmentSlots.eyebrow
                && e.slot != Item.EquipmentSlots.hair
                && e.slot != Item.EquipmentSlots.none) {
                itemsList += e.itemId + ","; // add all item IDs to a list, separated by commas
            }
        }
        PlayerPrefs.SetString("SavedPlayerEquipment", itemsList); // save list
    }
    public void LoadItems() {
        if (PlayerPrefs.HasKey("SavedPlayerEquipment")) {
            foreach (string s in PlayerPrefs.GetString("SavedPlayerEquipment").Split(',')) { // split by comma and loop through all item ids
                if (s != "") {
                    int itemId = System.Convert.ToInt32(s);
                    EquipItem(itemId);
                }
            }
        }
    }
}
