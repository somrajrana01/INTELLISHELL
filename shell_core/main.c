#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <libgen.h>
#include <limits.h>

#define MAX_INPUT_LEN 1024
#define MAX_CMD_LEN   16384
#define MAX_ARGS      100

/* ── Declarations ───────────────────────────────────────────────────────── */
void set_ai_module_path(const char *root_dir);
int  translate_nl_to_shell(const char *nl_input, char *out_cmd, size_t out_size);
void execute_command_str(char *cmd_str);
int  handle_builtin(char **args);

/* ── Resolve project root from binary location ──────────────────────────── */
static void resolve_project_root(char *root_out, size_t size)
{
    char exe_path[PATH_MAX] = {0};
    ssize_t len = readlink("/proc/self/exe", exe_path, sizeof(exe_path) - 1);
    if (len < 0)
    {
        if (getcwd(root_out, size) == NULL)
            strncpy(root_out, ".", size);
        return;
    }
    exe_path[len] = '\0';
    char *dir = dirname(exe_path);   /* shell_core/ */
    dir       = dirname(dir);        /* INTELLISHELL/ */
    strncpy(root_out, dir, size - 1);
    root_out[size - 1] = '\0';
}

/*
 * is_shell_commands
 * ----------------
 * Returns 1 if the first word is a known direct shell command
 * that should NOT be sent to the NL translator.
 * NOTE: "find" and "grep" are intentionally excluded so natural
 * language phrases like "find all python files" go to the translator.
 */
static int is_shell_command(const char *input)
{
    static const char *known[] = {
        "ls", "cd", "pwd", "echo", "cat", "rm", "cp", 
        "touch", "chmod", "chown", "ps", "kill",
        "top", "df", "du", "tar", "gzip", "unzip", "wget", "curl",
        "git", "make", "gcc", "python3", "python", "pip", "apt",
        "sudo", "man", "which", "export", "env", "clear",
        "exit", "help", "clear-context", NULL
    };
    char buf[256];
    strncpy(buf, input, sizeof(buf) - 1);
    buf[sizeof(buf) - 1] = '\0';
    char *first = strtok(buf, " \t");
    if (!first) return 0;
    for (int i = 0; known[i]; i++)
        if (strcmp(first, known[i]) == 0)
            return 1;
    return 0;
}

/* ── Main REPL ──────────────────────────────────────────────────────────── */
int main(void)
{
    char nl_input[MAX_INPUT_LEN];
    char shell_cmd[MAX_CMD_LEN];
    char project_root[PATH_MAX];

    resolve_project_root(project_root, sizeof(project_root));
    set_ai_module_path(project_root);

    printf("=================================\n");
    printf("  IntelliShell  (NL -> Shell)\n");
    printf("  Compiler Design Edition\n");
    printf("  Type 'help' or 'exit'\n");
    printf("=================================\n\n");

    while (1)
    {
        printf(">> ");
        fflush(stdout);

        if (fgets(nl_input, sizeof(nl_input), stdin) == NULL)
            break;

        nl_input[strcspn(nl_input, "\n")] = '\0';

        if (strlen(nl_input) == 0)
            continue;

        /* Tokenise for builtin check */
        char args_buf[MAX_INPUT_LEN];
        strncpy(args_buf, nl_input, sizeof(args_buf) - 1);
        args_buf[sizeof(args_buf) - 1] = '\0';

        char *args[MAX_ARGS];
        int   n   = 0;
        char *tok = strtok(args_buf, " \t\n");
        while (tok && n < MAX_ARGS - 1)
        {
            args[n++] = tok;
            tok = strtok(NULL, " \t\n");
        }
        args[n] = NULL;

        /* Built-ins first */
        if (handle_builtin(args))
            continue;

        /* Direct shell command — pass straight through */
        if (is_shell_command(nl_input))
        {
            execute_command_str(nl_input);
            continue;
        }

        /* Natural language — run through compiler pipeline */
        if (translate_nl_to_shell(nl_input, shell_cmd, sizeof(shell_cmd)) != 0)
        {
            fprintf(stderr, "[IntelliShell] Translation failed\n");
            continue;
        }

        printf("[cmd] %s\n", shell_cmd);
        execute_command_str(shell_cmd);
    }

    printf("\nGoodbye!\n");
    return 0;
}
