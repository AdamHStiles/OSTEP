#include <unistd.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <fcntl.h>
#include <sys/stat.h>
#include <sys/wait.h>

int main() {
    printf("hello (pid: %d)\n", (int) getpid());

    int rc = fork();
    if (rc < 0) { 
        // fork failed
        fprintf(stderr, "fork failed\n");
        exit(1);
    } else if (rc == 0) {
        // child proccess goes down this path
        close(STDOUT_FILENO); 
        open("./proc_api.output", O_CREAT|O_WRONLY|O_TRUNC, S_IRWXU);
        printf("child (pid: %d)\n", (int) getpid());
        char *myargs[3];
        myargs[0] = strdup("wc");
        myargs[1] = strdup("proc_api.c");
        myargs[2] = NULL; // marks the end of the array
        execvp(myargs[0], myargs);
    } else {
        // parent proccess goes down this path
        int rc_wait = wait(NULL);
        printf("parent of %d (rc_wait: %d) (pid: %d)\n", rc, rc_wait, (int) getpid());
    }
    return 0;
}
