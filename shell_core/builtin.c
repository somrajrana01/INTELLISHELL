#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

/*
 * handle_builtin
 * --------------
 * Returns 1 if the command was a built-in (handled here).
 * Returns 0 if it should be passed to the executor.gg
 */
int handle_builtin(char **args)
{
    if (!args || !args[0])
        return 0;

    if (strcmp(args[0], "exit") == 0)
    {
        printf("Exiting IntelliShell...\n");
        exit(0);
    }

    if (strcmp(args[0], "clear-context") == 0)
    {
        if (remove(".ai_context") == 0)
            printf("Context memory cleared.\n");
        else
            printf("No context file found.\n");
        return 1;
    }

    if (strcmp(args[0], "cd") == 0)
    {
        if (!args[1])
            fprintf(stderr, "cd: expected argument\n");
        else if (chdir(args[1]) != 0)
            perror("cd failed");
        return 1;
    }

    if (strcmp(args[0], "help") == 0)
    {
        printf("IntelliShell built-in commands:\n");
        printf("  cd <dir>        - Change directory\n");
        printf("  help            - Show this help message\n");
        printf("  exit            - Exit the shell\n");
        printf("  clear-context   - Clear AI memory\n");
        printf("\nNatural language input is automatically translated to shell commands.\n");
        printf("Example: 'find all python files' → find . -name '*.py'\n");
        return 1;
    }

    return 0;
}
