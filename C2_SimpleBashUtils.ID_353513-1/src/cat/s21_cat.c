#include "s21_cat.h"

Flags parse_flags(int argc, char* argv[]) {
  Flags flags = {0};
  struct option long_options[] = {{"number-nonblank", no_argument, NULL, 'b'},
                                  {"number", no_argument, NULL, 'n'},
                                  {"squeeze-blank", no_argument, NULL, 's'},
                                  {NULL, 0, NULL, 0}};
  int opt;
  while ((opt = getopt_long(argc, argv, "benstvET", long_options, NULL)) !=
         -1) {
    switch (opt) {
      case 'b':
        flags.b = 1;
        break;
      case 'e':
        flags.e = 1;
        flags.v = 1;
        break;
      case 'E':
        flags.e = 1;
        break;
      case 'n':
        flags.n = 1;
        break;
      case 's':
        flags.s = 1;
        break;
      case 't':
        flags.t = 1;
        flags.v = 1;
        break;
      case 'T':
        flags.t = 1;
        break;
      case 'v':
        flags.v = 1;
        break;
      default:
        fprintf(stderr, "usage: s21_cat [-benst] [file ...]\n");
        exit(1);
    }
  }
  if (flags.b) flags.n = 0;
  return flags;
}

void process_file(FILE* file, Flags flags) {
  int ch;
  int prev = '\n';
  int line_count = 1;
  int blank_line_count = 0;

  while ((ch = fgetc(file)) != EOF) {
    if (flags.s && ch == '\n' && prev == '\n') {
      blank_line_count++;
      if (blank_line_count > 1) continue;
    } else {
      blank_line_count = 0;
    }

    if (prev == '\n') {
      if (flags.b) {
        if (ch != '\n') printf("%6d\t", line_count++);
      } else if (flags.n) {
        printf("%6d\t", line_count++);
      }
    }

    if (ch == '\n') {
      if (flags.e) printf("$");
      printf("\n");
    } else if (ch == '\t') {
      if (flags.t)
        printf("^I");
      else
        printf("\t");
    } else if (flags.v) {
      if ((ch >= 0 && ch < 32) && ch != 9 && ch != 10)
        printf("^%c", ch + 64);
      else if (ch == 127)
        printf("^?");
      else
        printf("%c", ch);
    } else {
      printf("%c", ch);
    }
    prev = ch;
  }
}

void read_file(char* filename, Flags flags) {
  FILE* file = fopen(filename, "r");
  if (file == NULL) {
    perror("s21_cat");
    return;
  }
  process_file(file, flags);
  fclose(file);
}

int main(int argc, char* argv[]) {
  Flags flags = parse_flags(argc, argv);

  if (optind == argc) {
    process_file(stdin, flags);
  } else {
    for (int i = optind; i < argc; i++) {
      read_file(argv[i], flags);
    }
  }
  return 0;
}
