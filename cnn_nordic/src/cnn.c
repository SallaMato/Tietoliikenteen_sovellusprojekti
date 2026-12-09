#include "cnn.h"
#include "input.h"
#include "output.h"
#include <zephyr/logging/log.h>

void dense(float output[3])
{
    for(unsigned int o = 0; o < OUTPUT_SIZE; ++o)
    {
        // bias voidaan jo lisätä outputtiin
        output[o] = layer_biases[o];

        for(unsigned int i = 0; i < INPUT_SIZE; ++i)
        {
            // Lasketaan oikea offset weight indeksille
            unsigned int weight_index = i * OUTPUT_SIZE + o;

            // Kerrotaan jokainen input omalla painokertoimellaan
            output[o] += layer_input[i] * layer_weights[weight_index];
        }
    }
}

void print_output(float* output, unsigned int count)
{
    for(unsigned int i = 0; i < count; ++i)
        printk("%.2f, ", output[i]);
    printk("\n");
}

void print_expected()
{
    for(unsigned int i = 0; i < OUTPUT_SIZE; ++i)
        printk("%.2f, ", expected_output[i]);
    printk("\n");
}

void print_weights(unsigned int count)
{
    if(count > WEIGHTS_SIZE)
        count = WEIGHTS_SIZE;
    
    for(unsigned int i = 0; i < count; ++i)
        printk("%.2f", layer_weights[i]);
    printk("\n");
}