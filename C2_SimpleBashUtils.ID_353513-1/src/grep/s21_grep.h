#ifndef S21_GREP_H
#define S21_GREP_H

#define _GNU_SOURCE
#include <getopt.h>
#include <regex.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define BUFFER_SIZE 8192

typedef struct {
  int i;
  int v;
  int c;
  int n;
  int l;
  int e;
  int h;
  int s;
  int f;
  int o;
} Flags;

void add_pattern(char* pattern, char* pattern_buffer);
void load_patterns_from_file(char* filename, char* pattern_buffer);
Flags parse_flags(int argc, char* argv[], char* pattern_buffer);
void process_file(char* pattern, char* filename, Flags flags,
                  int print_filename);

#endif
