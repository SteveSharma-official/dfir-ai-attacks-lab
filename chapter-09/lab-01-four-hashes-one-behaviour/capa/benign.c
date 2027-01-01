#include <stdio.h>
#include <dirent.h>
#include <unistd.h>
#include <string.h>
#include <arpa/inet.h>
int main(void){
  DIR *d=opendir("."); struct dirent *e; FILE *f=fopen("SIM_list.txt","w");
  while(d && f && (e=readdir(d))) fprintf(f,"%s\n",e->d_name);
  if(d)closedir(d); if(f)fclose(f);
  struct sockaddr_in a; memset(&a,0,sizeof a); a.sin_family=AF_INET; a.sin_port=htons(9);
  inet_pton(AF_INET,"127.0.0.1",&a.sin_addr);
  int s=socket(AF_INET,SOCK_STREAM,0); connect(s,(struct sockaddr*)&a,sizeof a); close(s);
  return 0; }
