# Makefile pour le projet libperso

CC = gcc
CFLAGS = -Wall -Wextra -g
CPPFLAGS = -Isrc
OBJDIR = debug
SRCDIR = src
SOURCES = $(wildcard $(SRCDIR)/*.c)
OBJECTS = $(patsubst $(SRCDIR)/%.c,$(OBJDIR)/%.o,$(SOURCES))
DEPS = $(OBJECTS:.o=.d)
TARGET = $(OBJDIR)/libperso.exe

.PHONY: all clean run

all: $(TARGET)

-include $(DEPS)

$(OBJDIR):
	mkdir -p $(OBJDIR)

$(OBJDIR)/%.o: $(SRCDIR)/%.c | $(OBJDIR)
	$(CC) $(CFLAGS) $(CPPFLAGS) -MMD -MP -c $< -o $@

$(TARGET): $(OBJECTS)
	$(CC) $(CFLAGS) $(CPPFLAGS) $^ -o $@

clean:
	rm -rf $(OBJDIR)

run: $(TARGET)
	./$(TARGET)
