#include<bits/stdc++.h>
using namespace std;

#include "Student.hpp"

int main(){

    // =======================================================
    // HEAP OBJECT
    // =======================================================
    //
    // 'new' dynamically allocates memory on the heap and
    // returns the address of the object.
    Student* mike = new Student;

    // Pointer uses "->" operator to access members.
    // Equivalent to: (*mike).m_name
    mike->m_name = "Mike S";

    // Calling member function through pointer.
    mike->printName();

    // delete:
    // 1. Calls Destructor.
    // 2. Frees heap memory.
    // Every object created using 'new' should be deleted
    // to avoid memory leaks.
    delete mike;


    // =======================================================
    // STACK OBJECT
    // =======================================================
    //
    // Object is created directly on the stack.
    // Constructor is automatically called.
    Student dishu;

    // Stack object uses "." operator.
    dishu.m_name = "Dishu";

    // Calling member function using "." operator.
    dishu.printName();
    Student aman;
    aman.m_name = "Aman";
    aman.printName();

    // No delete required.
    // Destructor is automatically called when main() ends.

    return 0;
}
