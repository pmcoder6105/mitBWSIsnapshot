using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class ArmatureScript : MonoBehaviour {
    public Avatar avatar_m;
    public Avatar avatar_f;
    public Avatar avatar_child_m;
    public Avatar avatar_child_f;
    public Animator anim;
    // Start is called before the first frame update
    void Awake()
    {
        anim = GetComponent<Animator>();
    }

    // Update is called once per frame
    void Update()
    {
        
    }
}
