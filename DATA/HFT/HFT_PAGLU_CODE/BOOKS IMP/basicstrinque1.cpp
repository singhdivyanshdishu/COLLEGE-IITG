#include<bits/stdc++.h>

using namespace std;

int main(){


    string s, str = "";
    do{
        getline(cin,s);
        str = str + " " + s ;
    }while(s.substr(0,7)!=".......");
//   s= str.substr(1,str.size()-7);
  cout << str.substr(1,str.size()-8) ;

}
