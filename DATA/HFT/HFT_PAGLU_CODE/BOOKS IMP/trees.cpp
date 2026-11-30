#include<bits/stdc++.h>
using namespace std;

struct Node{
    Node* left;
    int data;
    Node* right;
};

int main(){

    /*
             n1
        n2       n3
    n4     n5 n6     n7
    */
    Node * n1 = new Node;
    Node * n2 = new Node;
    Node * n3 = new Node;
    Node * n4 = new Node;
    Node * n5 = new Node;
    Node * n6 = new Node;
    Node * n7 = new Node;
    n1 -> data = 10;
    n2 -> data = 20;
    n3 -> data = 30;
    n4 -> data = 40;
    n5 -> data = 50;
    n6 -> data = 60;
    n7 -> data = 70;
    n1 ->left = n2;
    n1->right = n3;
    n2->left = n4;
    n2->right = n5;
    n3->left = n6;
    n3->right = n7;




    cout<< n1->data<<endl;
}
