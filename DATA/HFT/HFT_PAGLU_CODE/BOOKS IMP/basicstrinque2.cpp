#include<bits/stdc++.h>

using namespace std;

int main(){

    int l = 0;

    string str =
    "I love CS3233 Competitive Programming. i also love AlGoRiThM";

    l = str.find("love");

    while(l != string::npos){

        cout << l << endl;

        l = str.find("love", l + 4);
    }

    return 0;
}
