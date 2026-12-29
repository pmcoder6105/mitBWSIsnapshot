using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class SunController : MonoBehaviour
{

    [SerializeField] private Material[] skyboxMaterials;
    
    public void Generate()
    {
        gameObject.transform.rotation = Quaternion.Euler(Random.Range(30,150),
                                                  Random.Range(-180,180),
                                                  Random.Range(-180,180));
        gameObject.GetComponent<Light>().color = new Color(Random.Range(254,255)/255f,
                                                    Random.Range(245,255)/255f,
                                                    Random.Range(150,220)/255f);
        gameObject.GetComponent<Light>().intensity = Random.Range(0.3f, 1.3f);
        
        RenderSettings.skybox = skyboxMaterials[Random.Range(0, skyboxMaterials.Length)];
    }
}
