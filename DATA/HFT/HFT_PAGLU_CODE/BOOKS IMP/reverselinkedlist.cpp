#include<bits/stdc++.h>
using namespace std;

struct Node{
    int data;
    Node* next;
};

void printList(Node* head){
    while(head != NULL){
        cout << head->data << "->";
        head = head->next;
    }
    cout << "NULL" << endl;
}

Node* insertRear(Node* head, int n){

    Node* temp = new Node;
    temp->data = n;
    temp->next = NULL;

    // empty list case
    if(head == NULL){
        return temp;
    }

    Node* curr = head;

    while(curr->next != NULL){
        curr = curr->next;
    }

    curr->next = temp;

    return head;
}


Node * reverseList(Node *head)
{

    Node *prev=NULL;
    Node *curr=head;
    Node *next;

    while(curr!= NULL){
        next=curr->next;
        curr->next = prev;
        prev=curr;
        curr=next;
    }
    return prev;

}
int main(){

    Node* head = NULL;

    int p = 10;

    while(p--){
        head = insertRear(head, rand()%10);
    }

    printList(head);

    head=reverseList(head);
    printList(head);
}



// #include<bits/stdc++.h>

// using namespace std;

// struct Node{
//     int data;
//     Node* next;
// };

// void printlist(Node* head){
//     while(head!=NULL)
//     {
//         cout << head->data << "->"  ;
//         head=head->next;
//     }
//     cout<<"NULL";
// }
// void insertRear(Node* head,int n){
//     Node* temp = new Node;
//     temp->data = n;
//     while(head->next!=NULL){
//       head=head->next;
//     }
//     head->next = temp;
//     temp->next=NULL;
// }



// int main(){
//     int p=10;
//     Node * head=NULL;
//     while(p--){
//     insertRear(head,rand()%10);
//     }
//     printlist(head);
// }
