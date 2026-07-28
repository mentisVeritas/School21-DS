#include "s21_grep.h"

void add_pattern(char* pattern, char* pattern_buffer) {
  if (pattern == NULL) return;
  if (strlen(pattern_buffer) > 0) {
    strcat(pattern_buffer, "|");
  }
  if (strlen(pattern) == 0) {
    strcat(pattern_buffer, ".");
  } else {
    strcat(pattern_buffer, pattern);
  }
}

void load_patterns_from_file(char* filename, char* pattern_buffer) {
  FILE* f = fopen(filename, "r");
  if (!f) {
    fprintf(stderr, "grep: %s: No such file or directory\n", filename);
    exit(1);
  }
  char line[4096];
  while (fgets(line, sizeof(line), f)) {
    int len = strlen(line);
    if (len > 0 && line[len - 1] == '\n') line[len - 1] = '\0';
    add_pattern(line, pattern_buffer);
  }
  fclose(f);
}

Flags parse_flags(int argc, char* argv[], char* pattern_buffer) {
  Flags flags = {0};
  int opt;
  while ((opt = getopt(argc, argv, "ivcnle:hsof:")) != -1) {
    switch (opt) {
      case 'i':
        flags.i = 1;
        break;
      case 'v':
        flags.v = 1;
        break;
      case 'c':
        flags.c = 1;
        break;
      case 'n':
        flags.n = 1;
        break;
      case 'l':
        flags.l = 1;
        break;
      case 'e':
        flags.e = 1;
        add_pattern(optarg, pattern_buffer);
        break;
      case 'h':
        flags.h = 1;
        break;
      case 's':
        flags.s = 1;
        break;
      case 'o':
        flags.o = 1;
        break;
      case 'f':
        flags.f = 1;
        load_patterns_from_file(optarg, pattern_buffer);
        break;
    }
  }
  return flags;
}

void print_match(regex_t* regex, char* line, Flags flags, char* filename,
                 int line_count, int print_filename) {
  regmatch_t match;
  char* ptr = line;
  while (regexec(regex, ptr, 1, &match, 0) == 0) {
    if (print_filename && !flags.h) printf("%s:", filename);
    if (flags.n) printf("%d:", line_count);
    for (int k = match.rm_so; k < match.rm_eo; k++) putchar(ptr[k]);
    putchar('\n');
    ptr += match.rm_eo;
  }
}

void print_line(char* line, Flags flags, char* filename, int line_count,
                int print_filename) {
  if (print_filename && !flags.h) printf("%s:", filename);
  if (flags.n) printf("%d:", line_count);
  printf("%s", line);
  if (line[strlen(line) - 1] != '\n') printf("\n");
}

void process_line(char* line, regex_t* regex, Flags flags, char* filename,
                  int line_count, int print_filename, int* match_count) {
  int match = regexec(regex, line, 0, NULL, 0);
  int success = (match == 0 && !flags.v) || (match != 0 && flags.v);

  if (success) {
    (*match_count)++;
    if (!flags.c && !flags.l) {
      if (flags.o && !flags.v) {
        print_match(regex, line, flags, filename, line_count, print_filename);
      } else {
        print_line(line, flags, filename, line_count, print_filename);
      }
    }
  }
}

void process_file(char* pattern, char* filename, Flags flags,
                  int print_filename) {
  FILE* file = fopen(filename, "r");
  if (!file) {
    if (!flags.s) perror(filename);
    return;
  }
  regex_t regex;
  int cflags = REG_EXTENDED | (flags.i ? REG_ICASE : 0);
  if (regcomp(&regex, pattern, cflags) != 0) {
    fprintf(stderr, "grep: Could not compile regex\n");
    fclose(file);
    return;
  }
  char line[4096];
  int line_count = 1, match_count = 0;
  while (fgets(line, sizeof(line), file)) {
    process_line(line, &regex, flags, filename, line_count++, print_filename,
                 &match_count);
    if (flags.l && match_count > 0) {
      printf("%s\n", filename);
      break;
    }
  }
  if (flags.c) {
    if (print_filename && !flags.h) printf("%s:", filename);
    printf("%d\n", match_count);
  }
  regfree(&regex);
  fclose(file);
}

int main(int argc, char* argv[]) {
  char pattern_buffer[BUFFER_SIZE] = {0};
  Flags flags = parse_flags(argc, argv, pattern_buffer);

  if (!flags.e && !flags.f) {
    if (optind >= argc) return 0;
    add_pattern(argv[optind++], pattern_buffer);
  }

  int print_filenames = (argc - optind > 1);
  for (int i = optind; i < argc; i++) {
    process_file(pattern_buffer, argv[i], flags, print_filenames);
  }
  return 0;
}
