#ifndef CNN_H
#define CNN_H

// Layers
void dense(float output[3]);

// Helpers
void print_output(float* output, unsigned int count);
void print_expected();
void print_weights(unsigned int count);

#endif