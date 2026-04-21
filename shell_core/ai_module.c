#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_CMD_LEN  16384
#define MAX_ESC_LEN  8192
#define PYTHON_CMD   "python3"

static char g_translator_path[MAX_CMD_LEN] = "";

void set_ai_module_path(const char *root_dir)
{
    snprintf(g_translator_path, sizeof(g_translator_path),
             "%s/ai_module/translator.py", root_dir);
}

/*
 * escape_for_shell — escapes single quotes in input
 * so it is safe inside a single-quoted shell argument.
 */
static void escape_for_shell(const char *input, char *escaped, size_t size)
{
    size_t i = 0, j = 0;
    while (input[i] != '\0' && j + 5 < size)
    {
        if (input[i] == '\'')
        {
            escaped[j++] = '\'';
            escaped[j++] = '\\';
            escaped[j++] = '\'';
            escaped[j++] = '\'';
        }
        else
        {
            escaped[j++] = input[i];
        }
        i++;
    }
    escaped[j] = '\0';
}

/*
 * translate_nl_to_shell
 * ---------------------
 * Calls translator.py with the user's natural language input
 * and returns the generated shell command in out_cmd.
 * Returns 0 on success, -1 on failure.
 */
int translate_nl_to_shell(const char *nl_input, char *out_cmd, size_t out_size)
{
    char escaped[MAX_ESC_LEN];
    char command[MAX_CMD_LEN];
    FILE *fp;

    if (g_translator_path[0] == '\0')
    {
        fprintf(stderr, "[ai_module] Translator path not set.\n");
        return -1;
    }

    escape_for_shell(nl_input, escaped, sizeof(escaped));

    snprintf(command, sizeof(command),
             "%s '%s' '%s' 2>&1",
             PYTHON_CMD, g_translator_path, escaped);

    fp = popen(command, "r");
    if (fp == NULL)
    {
        perror("[ai_module] Failed to invoke translator");
        return -1;
    }

    if (fgets(out_cmd, (int)out_size, fp) == NULL)
    {
        pclose(fp);
        fprintf(stderr, "[ai_module] Translator returned no output\n");
        return -1;
    }

    out_cmd[strcspn(out_cmd, "\n")] = '\0';
    pclose(fp);
    return 0;
}
