CXX ?= g++
CXXFLAGS ?= -O3 -std=c++17 -Wall

build/correlateFlow: cpp/correlateFlow.cpp
	mkdir -p build
	$(CXX) $(CXXFLAGS) $< -o $@

.PHONY: clean
clean:
	$(RM) -r build
