#ifndef STUDENT_HPP
#define STUDENT_HPP 

class Student{
public:

    // ===================== CONSTRUCTOR =====================
    // Automatically called whenever a Student object is created.
    Student(){
        cout << "Constructor " << m_name << endl;
    }

    // ===================== DESTRUCTOR ======================
    // Automatically called whenever a Student object is destroyed.
    // Heap Object  -> called when delete is used.
    // Stack Object -> called automatically when object goes out of scope.
    ~Student(){
        cout << "Destructor " << m_name << endl;
    }

    // ================= MEMBER FUNCTION =====================
    // Member functions can directly access all data members
    // (both public and private) of the class.
    void printName(){
        cout << "Name is " << m_name << endl;
    }

    // private:
public:

    // ================== DATA MEMBER ========================
    // Stores the state (attributes/properties) of the object.
    //
    // public  -> Accessible directly from outside the class.
    //            Example: mike->m_name = "Mike";
    //
    // private -> Accessible only inside the class.
    //            External code must use public member functions
    //            (getters/setters).
    //
    // Data hiding using private is called ENCAPSULATION.
    string m_name;
};
