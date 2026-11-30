#include<bits/stdc++.h>
using namespace std;


// ============================================================
//                         CLASS
// ============================================================
//
// A class groups:
// 1. Data (member variables)
// 2. Functions (member functions)
//
// Objects are instances of a class.
class Vector3{
public:

    // Three data members representing a 3D vector.
    float x, y, z;
};


int main(){

    // ========================================================
    //                 OBJECT CREATION
    // ========================================================
    //
    // myVector is an object of class Vector3.
    //
    // Since x, y and z are public, they can be accessed
    // directly using the "." operator.

    Vector3 myVector;

    myVector.x = 1.0f;
    myVector.y = 2.0f;
    myVector.z = 3.0f;


    // ========================================================
    //                 OBJECT COPY / ASSIGNMENT
    // ========================================================
    //
    // Create another Vector3 object.
    Vector3 myVector2;

    // Assign one object to another.
    //
    // For a class containing normal value-type members,
    // C++ performs MEMBER-WISE COPY ASSIGNMENT by default.
    //
    // Conceptually:
    //
    // myVector2.x = myVector.x;
    // myVector2.y = myVector.y;
    // myVector2.z = myVector.z;
    //
    // So after this:
    //
    // myVector  = {1, 2, 3}
    // myVector2 = {1, 2, 3}

    myVector2 = myVector;


    // Access myVector2's members using "." because
    // myVector2 is an object, not a pointer.

    cout << myVector2.x << " , "
         << myVector2.y << " , "
         << myVector2.z << endl;


    return 0;
}
