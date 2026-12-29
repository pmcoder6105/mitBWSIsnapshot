using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class GenerateBuildings : MonoBehaviour {
    
    [Header("Config")]
    
    // building number to generate left/right
    public int bngl;
    public int bngr;
    // random positions and rotations
    public float randomPosition;
    public float randomSpacing;
    public float randomScaleMin;
    public float randomScaleMax;
    public float randomRotation;

    [Header("Development")]

    // used for callibration
    public Transform[] startLocationLeft;
    public Transform[] startLocationRight;
    public Transform[] endLocationLeft;
    public Transform[] endLocationRight;

    // building prefab list
    public List<GameObject> buildings;
    public List<Material> buildingMaterials;

    public List<GameObject> sideWalks;
    public GameObject road;
    public List<Material> sidewalkMaterials;
    public List<Material> roadMaterials;

    // cache building bounds
    private List<Bounds> bounds;
    
    [SerializeField] GameObject[] buildingPrefabs;

    // initial generation!!!
    private void Start() {

        // cache building bounds
        bounds = new List<Bounds>();
        foreach (GameObject obj in buildings) CacheBounds(obj);

        // ensure variable conditions
        if (randomSpacing < 0) randomSpacing = 0;
        if (randomScaleMin > randomScaleMax) 
            randomScaleMax = randomScaleMin;

        // generate buildings
        Generate();
        
    }

    // given a gameobject, finds, combines, and caches the bounds
    private void CacheBounds(GameObject obj) {

        var renderers = obj.GetComponentsInChildren<Renderer>();
       
        var combinedBounds = renderers[0].bounds;
        foreach (Renderer render in renderers) {
            render.material = buildingMaterials[Random.Range(0, buildingMaterials.Count)];
            if (render != renderers[0]) 
                combinedBounds.Encapsulate(render.bounds);
        }
        bounds.Add(combinedBounds);

    }

    // generate sets
    private void GenerateSet(int count, Transform start, Transform end) {

        // cache used to find z building position
        float z_cache = 0;

        // generate a random number of buildings
        for (int i = 0; i < count; i++) {

            // random building index
            int rand_index = Random.Range(0, buildings.Count);

            // random positions
            float rand_pos = Random.Range(-randomPosition, randomPosition);
            Vector3 pos = (end.position + 
                start.position) / 2;
            Vector3 dif = (end.position - 
                start.position) / 2;
            pos = pos + rand_pos * dif;
            // find the right z location
            pos.z -= z_cache - Random.Range(0, randomSpacing);
            // approximate side bounds
            if ((pos + bounds[rand_index].extents - 
                end.position).x > 0) {
                pos.x = end.position.x - 
                bounds[rand_index].extents.x;
            } else if ((pos - bounds[rand_index].extents - 
                start.position).x < 0) {
                pos.x = start.position.x + 
                bounds[rand_index].extents.x;
            }
            // approximate height bounds
            float offset = bounds[rand_index].min.y - 0.5f;
            pos.y = pos.y + offset;
            // cache z value
            z_cache -= 3 * bounds[rand_index].extents.z;
            // random rotation
            float rand_rot = Random.Range(-randomRotation, randomRotation);
            Quaternion quat = new Quaternion(0f, rand_rot, 0f, 1);

            // instantiate building object
            var obj = GameObject.Instantiate(buildings[rand_index],
            pos, quat);
        
            // for organizing the inspector
            obj.transform.SetParent(this.transform);
            obj.SetActive(true);
            // obj.GetComponent<Material>() = buildingMaterials[Random.Range(0, buildingMaterials.Count)];

            // random scale
            obj.transform.localScale += 
                new Vector3(Random.Range(randomScaleMin, randomScaleMax),
                    Random.Range(randomScaleMin, randomScaleMax),
                    Random.Range(randomScaleMin, randomScaleMax));

        }

    }

    // generate each side
        // make this a little cleaner...
    public void Generate() {

        // clean up previous children
            // might be better to cache rather than destroy...
        foreach (Transform obj in this.transform)
            GameObject.Destroy(obj.gameObject);

        // generate buildings    
        GenerateSet(bngl, startLocationLeft[0], endLocationLeft[0]);
        GenerateSet(bngl, startLocationLeft[1], endLocationLeft[1]);
        GenerateSet(bngr, startLocationRight[0], endLocationRight[0]);
        GenerateSet(bngr, startLocationRight[1], endLocationRight[1]);

        Material sidewalkmaterial = sidewalkMaterials[Random.Range(0, sidewalkMaterials.Count)];
        foreach (GameObject sidewalk in sideWalks)
            sidewalk.GetComponent<Renderer>().material = sidewalkmaterial;
    
        road.GetComponent<Renderer>().material = roadMaterials[Random.Range(0, roadMaterials.Count)];


        for (int i = 0; i < buildingPrefabs.Length; i++)
        {
            int rot = Random.Range(1, 3);
            if (rot == 1)
            {
                buildingPrefabs[i].GetComponent<Transform>().transform.eulerAngles = new Vector3(0, 180f, 0);
            } else  if (rot == 2)
            {
                buildingPrefabs[i].GetComponent<Transform>().transform.eulerAngles = new Vector3(0, 270f, 0);
            }
        }

    }

}
