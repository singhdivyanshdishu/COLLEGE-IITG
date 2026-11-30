#include<bits/stdc++.h>

using namespace std;

int main (){

    set<int > s1;
    s1.insert(3);
    s1.insert(2);
    s1.insert(-4);
    s1.insert(3);

    s1.erase(3);

    auto it = s1.begin();

    cout << *(it++) << endl;
    cout << *it<<endl;

    // for(int x : s1){
    //     cout<< x << " "<< endl;
    // }

    // cout<< "size" << " " <<s1.size();


    // // s1.clear();
    // cout <<"\n"<< s1.empty();
}
