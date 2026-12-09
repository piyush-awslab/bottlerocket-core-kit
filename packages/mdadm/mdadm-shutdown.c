#include <stdio.h>
#include <unistd.h>

int main(void)
{
    char *const argv[] = { "/sbin/mdadm", "--wait-clean", "--scan", NULL };

    execv(argv[0], argv);
    perror("mdadm.shutdown");
    return 127;
}
