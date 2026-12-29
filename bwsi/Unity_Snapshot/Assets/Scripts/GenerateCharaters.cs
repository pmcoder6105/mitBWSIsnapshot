using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using RPGCharacters;
using System.Data;
using System.Text;


class Person{
    public string Name="Default";
    public int hairstyle;
    public Vector3 pos;
    public float size;
    public Quaternion rot;
    public float randomPosition = 1f; // between +/- 1
    public float randomRotation = 0.5f; // any number
    public float heightOffset = -0.89f;
    public string itemName;
    public GameObject character;
    public GameObject parent;
    public Bounds bounds;
    public Transform start;
    public Transform end;

    public int item;
    public List<int> possibleItems = new List<int>{0,
                                                    21,69,72,73,
                                                    140,141,142,
                                                    152,67,68
                                                    };
    public List<float> possibleItemsWeights = new List<float>{30,
                                                            3,3,3,3,
                                                            4,4,4,
                                                            4,4,4,
                                                            };
    public List<string> possibleItemNames = new List<string>{"None",
                                                            "Bow","Bow","Bow","Bow",
                                                            "Hammer","Hammer","Hammer",
                                                            "Staff","Staff","Staff",
                                                            };
    Color skincolor;
    public List<Color> skinColors = GenerateCharaters.humanSkinColors;

    Color haircolor;
    public List<Color> haircolors = GenerateCharaters.hairColors;

    public int sex;
    public float maleProb=0.5f;
    
    public bool child;
    public float childProb=0.2f;
    
    public bool injured;
    public float injuredProb=0.2f;
    
    public List<int> maleHaircuts = new List<int>{0,1,2,3,4,5,6,7};
    public List<int> femaleHaircuts = new List<int>{1,3,7,8,9,10,11,12,13};
    public Person(Bounds bounds_, GameObject character_, GameObject parent_, Transform start_, Transform end_){
        character = character_;
        start = start_;
        end = end_;
        parent = parent_;
        bounds = bounds_;
        injuredProb = 0.2f;
    }
    public virtual void init_person(){
        // create gameobject
        GameObject obj = GameObject.Instantiate(character, pos, rot);
        obj.transform.Rotate(new Vector3(0f, 180f, 0f));

        if (injured) {
            // rotate 90 degrees
            obj.transform.Rotate(new Vector3(90f, 0f,0f));// Random.Range(100f, 260f)));
            if (Random.Range(0, 2)==1) obj.transform.Rotate(new Vector3(0f, 180f,0f));// Random.Range(100f, 260f)));
            obj.transform.position = new Vector3(obj.transform.position.x, 0.3f, obj.transform.position.z);
        }

        // randomize character values
        NpcEquipment npc = obj.GetComponent<NpcEquipment>();
        // npc.hairColor = haircolor;      // there is a bug where changing hairstyles makes the people bald
        npc.ChangeGender(sex);
        npc.ChangeSkinColor(skincolor);
        npc.ChangeHairstyle(hairstyle);        
        npc.items.Add(item);
        npc.isChild = child;              
        obj.transform.SetParent(parent.transform);
        obj.transform.localScale *= size;
    }
    public virtual void randomizeAttributes(){

        sex = (Random.Range(0f,1f) < maleProb ? 1 : 0);
        child = (Random.Range(0f,1f) < childProb);

        if (sex==1){
            hairstyle = femaleHaircuts[Random.Range(0, femaleHaircuts.Count)];
        } else {
            hairstyle = maleHaircuts[Random.Range(0, maleHaircuts.Count)];
        }

        skincolor = skinColors[Random.Range(0, skinColors.Count)];
        haircolor = haircolors[Random.Range(0, haircolors.Count)];

        int itemIndex = getRandomClass(possibleItemsWeights);
        item = possibleItems[itemIndex];
        itemName = possibleItemNames[itemIndex];

        size = Random.Range(0.95f,1.05f);

        if (Random.Range(0f, 1f)<injuredProb){
            injured=true;
        }
    }
    public virtual void randomizePosition(){
        float rand_pos = Random.Range(-randomPosition, randomPosition);
        pos = (end.position + start.position) / 2;
        Vector3 dif = (end.position - start.position) / 2;
        pos = pos + rand_pos * dif;
        // random z position
        rand_pos = Random.Range(-randomPosition, randomPosition);
        pos.z = rand_pos * dif.magnitude;

        // approximate side bounds
        if ((pos + bounds.extents - end.position).x > 0) {
            pos.x = end.position.x - bounds.extents.x;
        } else if ((pos - bounds.extents - start.position).x < 0) {
            pos.x = start.position.x + bounds.extents.x;
        }

        // approximate height bounds
        pos.y = bounds.extents.y + heightOffset;

        // random rotation
        float rand_rot = Random.Range(-randomRotation, randomRotation);
        rot = new Quaternion(0f, rand_rot, 0f, 1);
    }
    
    private Color hexToColor(string hex){
        Color colorFromHex;
        ColorUtility.TryParseHtmlString(hex, out colorFromHex);
        return colorFromHex;
    }
    private int getRandomClass(List<float> weights){
        int randomIndex = 0;
        float sum = 0;
        for (int i =0;i<weights.Count;i++){
            sum+=weights[i];
        }
        float rand = Random.Range(0f,1f);
        float currsum = 0f;
        for (int i =0;i<weights.Count;i++){
            currsum+=weights[i];
            if (rand<currsum/sum){
                randomIndex=i;
                break;
            }
        }
        return randomIndex;
    }
}
// example subclass
class Zombie : Person{
    public Zombie(Bounds bounds_, GameObject character_, GameObject parent_, Transform start_, Transform end_)
     : base(bounds_,character_, parent_,start_,end_)
     {
        childProb = 0.1f;
        injuredProb = 0.5f;
        skinColors = GenerateCharaters.zombieSkinColors;
        Name="Zombie";
    }
}
// example subclass
class BigZombie : Zombie{
    
    public BigZombie(Bounds bounds_, GameObject character_, GameObject parent_, Transform start_, Transform end_)
     : base(bounds_,character_, parent_,start_,end_)
     {
        // cannot be injured or child
        injuredProb = 0.0f;
        childProb = 0.0f;
        Name="BigZombie";

        // cannot hold any items
        possibleItems = new List<int>{0};
        possibleItemsWeights = new List<float>{1};
        possibleItemNames = new List<string>{"None"};
    }
    public override void randomizeAttributes(){
        base.randomizeAttributes();

        // bigger than other zombies
        size = Random.Range(1.4f,2.0f);
    }
}
public class GenerateCharaters : MonoBehaviour {
    
    [Header("Config")]
    public static List<Color> humanSkinColors;
    public List<Color> humanSkinColors_;
    public static List<Color> zombieSkinColors;
    public List<Color> zombieSkinColors_;
    public static List<Color> hairColors;
    public List<Color> hairColors_;
    public DataTable ds;

    [Header("Development")]
    public GameObject character;
    public Bounds bounds;
    public Transform start;
    public Transform end;

    public int count;
    private int count1;
    private string filename;
    List<List<string>> data;
    public void Start() {
        count=0;
        count1=1;
        bounds = CacheBounds(character);

        humanSkinColors = humanSkinColors_;
        zombieSkinColors = zombieSkinColors_;
        hairColors = hairColors_;

        // make dataset
        ds = new DataTable();

        DataColumn column;
        column = new DataColumn();
        column.DataType = System.Type.GetType("System.String");
        column.ColumnName = "Class";
        column.ReadOnly = false;
        column.Unique = false;
        ds.Columns.Add(column);

        column = new DataColumn();
        column.DataType = System.Type.GetType("System.Boolean");
        column.ColumnName = "Injured";
        column.ReadOnly = false;
        column.Unique = false;
        ds.Columns.Add(column);

        column = new DataColumn();
        column.DataType = System.Type.GetType("System.String");
        column.ColumnName = "Gender";
        column.ReadOnly = false;
        column.Unique = false;
        ds.Columns.Add(column);
        
        column = new DataColumn();
        column.DataType = System.Type.GetType("System.String");
        column.ColumnName = "Item";
        column.ReadOnly = false;
        column.Unique = false;
        ds.Columns.Add(column);

        column = new DataColumn();
        column.DataType = System.Type.GetType("System.String");
        column.ColumnName = "Filename";
        column.ReadOnly = false;
        column.Unique = false;
        ds.Columns.Add(column);
    }
    public void Update(){
        if (count1 == count){
            ScreenCapture.CaptureScreenshot(filename);
            count1+=1;
        }
    }
    // given a gameobject, finds, combines, and returns the bounds
    private Bounds CacheBounds(GameObject obj) {

        var renderers = obj.GetComponentsInChildren<Renderer>();
        var combinedBounds = renderers[0].bounds;
        foreach (Renderer render in renderers) {
            if (render != renderers[0]) 
                combinedBounds.Encapsulate(render.bounds);
        }
        return combinedBounds;

    }

    public void Generate() {

        // cleanup old character
        Item[] items = FindObjectsOfType<Item>();
        foreach (Item item in items) {
            GameObject.Destroy(item.gameObject);
        }
        foreach (Transform obj in this.transform) {
            GameObject.Destroy(obj.gameObject);
        }

        // add character
        GenerateSet();
    }
    private int getRandomClass(List<float> weights){
        int randomIndex = 0;
        float sum = 0;
        for (int i =0;i<weights.Count;i++){
            sum+=weights[i];
        }
        float rand = Random.Range(0f,1f);
        float currsum = 0f;
        for (int i =0;i<weights.Count;i++){
            currsum+=weights[i];
            if (rand<currsum/sum){
                randomIndex=i;
                break;
            }
        }
        return randomIndex;
    }
    // generate characters
    public void GenerateSet() {
        // relative probability of class appearances in dataset
        List<float> classWeights = new List<float>{50f,50f};
        int classIndex = getRandomClass(classWeights);

        Person p = null;
        switch (classIndex){
            case 0:
                p = new Zombie(bounds,character,this.gameObject,start,end);
                break;
            case 1:
                p = new Person(bounds,character,this.gameObject,start,end);
                break;
        }

        // initialize character
        p.randomizePosition();
        p.randomizeAttributes();
        p.init_person();

        // add row to file
        DataRow row;
        row = ds.NewRow();
        row["Class"] = p.Name;
        row["Injured"] = p.injured;
        if (p.sex==0) row["Gender"] ="Male";
        else row["Gender"] ="Female";
        row["Item"] = p.itemName;
        filename = "DataFolder/" +  "test" + "_" + count.ToString("00000") +".png";
        row["Filename"] = filename;
        ds.Rows.Add(row);  
    }
    public void writeFile(string Name){
        StringBuilder fileContent = new StringBuilder();

        foreach (var col in ds.Columns) 
        {
            fileContent.Append(col.ToString() + ",");
        }

        fileContent.Replace(",", System.Environment.NewLine, fileContent.Length - 1, 1);

        foreach (DataRow dr in ds.Rows) 
        {
            foreach (var column in dr.ItemArray) 
            {
                fileContent.Append("\"" + column.ToString() + "\",");
            }

            fileContent.Replace(",", System.Environment.NewLine, fileContent.Length - 1, 1);
        }
        System.IO.File.WriteAllText(Name+".csv", fileContent.ToString());
    }
}