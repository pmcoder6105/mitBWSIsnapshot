using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class CentralController : MonoBehaviour {

    [Header("Config")]
    public int N = 2000;

    [Header("Development")]
    public GenerateBuildings generateBuildings;
    public GenerateCharaters generateCharaters;
    public GameObject lightSource;

    public void Update() {

        if (Input.GetKeyDown(KeyCode.Space)) {
            Debug.Log("Screenshots started!!!");
            StartCoroutine(Generate(false, N));
        }

        if (Input.GetKeyDown(KeyCode.T)) {
            Debug.Log("Testing!!!");
            generateBuildings.Generate();
            generateCharaters.Generate();
            lightSource.GetComponent<SunController>().Generate();
        }
    }

    public IEnumerator Generate(bool testing, int n) {

        int counter = 0;

        while (counter < n) {

            generateBuildings.Generate();
            generateCharaters.Generate();
            lightSource.GetComponent<SunController>().Generate();
            yield return new WaitForSeconds(Random.Range(1f,1.5f));
            generateCharaters.count+=1; // this tells the program to take a screenshot
            yield return new WaitForSeconds(0.5f);
            counter++;
        }
        generateCharaters.writeFile("metadata");

    }

}
