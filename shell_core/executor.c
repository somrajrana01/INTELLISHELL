#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/wait.h>
#include <sys/types.h>
#include <sys/stat.h>

#define MAX_ARGS 100

/*
 * tokenizesfs
 * --------
 * Splits a string by whitespace into args[]. Caller must provide
 * an array of at least MAX_ARGS pointers. Returns number of tokens.
 * Modifies the input string in-place (strtok).
 */
static int tokenize(char *line, char **args)
{
    int j = 0;
    char *tok = strtok(line, " \t\n");
    while (tok && j < MAX_ARGS - 1)
    {
        args[j++] = tok;
        tok = strtok(NULL, " \t\n");
    }
    args[j] = NULL;
    return j;
}

/*
 * execute_command
 * ---------------
 * Forks and execs a tokenized argument list.
 * Handles simple I/O redirection (> and <).
 */
void execute_command(char **args)
{
    if (!args || !args[0])
        return;

    pid_t pid = fork();
    if (pid == 0)
    {
        /* Child: scan for redirection operators */
        int i = 0, fd;
        while (args[i] != NULL)
        {
            if (strcmp(args[i], ">") == 0 && args[i + 1])
            {
                fd = open(args[i + 1], O_WRONLY | O_CREAT | O_TRUNC, 0644);
                if (fd < 0) { perror("open"); exit(EXIT_FAILURE); }
                dup2(fd, STDOUT_FILENO);
                close(fd);
                args[i] = NULL;   /* truncate arg list here */
                break;
            }
            if (strcmp(args[i], "<") == 0 && args[i + 1])
            {
                fd = open(args[i + 1], O_RDONLY);
                if (fd < 0) { perror("open"); exit(EXIT_FAILURE); }
                dup2(fd, STDIN_FILENO);
                close(fd);
                args[i] = NULL;
                break;
            }
            i++;
        }
        execvp(args[0], args);
        perror("Command failed");
        exit(EXIT_FAILURE);
    }
    else if (pid > 0)
    {
        wait(NULL);
    }
    else
    {
        perror("Fork failed");
    }
}

/*
 * execute_command_str
 * -------------------
 * Convenience wrapper: tokenizes a raw command string then executes it.
 * The string is modified in-place.
 */
void execute_command_str(char *cmd_str)
{
    pid_t pid = fork();
    if (pid == 0)
    {
        execl("/bin/sh", "sh", "-c", cmd_str, NULL);
        perror("exec failed");
        exit(EXIT_FAILURE);
    }
    else if (pid > 0)
    {
        int status;
        waitpid(pid, &status, 0);   /* ← must be waitpid, not wait(NULL) */
    }
    else
    {
        perror("fork failed");
    }
}

/*
 * execute_pipeline
 * ----------------
 * Handles commands joined by '|'.
 * Each segment is run as a separate forked process with pipes
 * connecting stdout→stdin between adjacent segments.
 */
void execute_pipeline(char *input_line)
{
    char *commands[10];
    int num_cmds = 0;

    /* Split on '|' */
    char *seg = strtok(input_line, "|");
    while (seg && num_cmds < 10)
    {
        commands[num_cmds++] = seg;
        seg = strtok(NULL, "|");
    }

    if (num_cmds == 1)
    {
        /* No pipe — single command */
        execute_command_str(commands[0]);
        return;
    }

    int in_fd = STDIN_FILENO;

    for (int i = 0; i < num_cmds; i++)
    {
        int pipefd[2] = {-1, -1};
        int is_last = (i == num_cmds - 1);

        if (!is_last)
        {
            if (pipe(pipefd) < 0)
            {
                perror("pipe");
                return;
            }
        }

        pid_t pid = fork();
        if (pid == 0)
        {
            /* Redirect stdin from previous pipe */
            if (in_fd != STDIN_FILENO)
            {
                dup2(in_fd, STDIN_FILENO);
                close(in_fd);
            }
            /* Redirect stdout to next pipe (not for last command) */
            if (!is_last)
            {
                dup2(pipefd[1], STDOUT_FILENO);
                close(pipefd[0]);
                close(pipefd[1]);
            }

            char *args[MAX_ARGS];
            /* Make a local copy so strtok doesn't stomp shared memory */
            char seg_copy[1024];
            strncpy(seg_copy, commands[i], sizeof(seg_copy) - 1);
            seg_copy[sizeof(seg_copy) - 1] = '\0';
            tokenize(seg_copy, args);

            execvp(args[0], args);
            perror("Pipeline command failed");
            exit(EXIT_FAILURE);
        }
        else if (pid > 0)
        {
            /* Parent: close write end, save read end for next iteration */
            if (in_fd != STDIN_FILENO)
                close(in_fd);
            if (!is_last)
            {
                close(pipefd[1]);
                in_fd = pipefd[0];
            }
            wait(NULL);
        }
        else
        {
            perror("Fork failed");
            return;
        }
    }
}
