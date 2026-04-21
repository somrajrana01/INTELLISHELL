# IntelliShell Makefile
# Usage:
#   make          - build the shell binary
#   make clean    - remove build artifacts
#   make train    - retrain the intent model

CC      = gcc
CFLAGS  = -Wall -Wextra -g -I.
SRCS    = main.c ai_module.c executor.c builtin.c
OBJS    = $(SRCS:.c=.o)
TARGET  = intellishell

.PHONY: all clean train

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) $(CFLAGS) -o $@ $^

%.o: %.c
	$(CC) $(CFLAGS) -c -o $@ $<

train:
	@echo "Training intent model..."
	cd ../ai_module && python3 train_intent_model.py

clean:
	rm -f $(OBJS) $(TARGET)
