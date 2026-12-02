#include <zephyr/kernel.h>
#include <math.h>
#include "confusion.h"
#include "forest.h"

int CM[6][6]= {0};

void printConfusionMatrix(void)
{
	printk("Confusion matrix = \n");
	printk("   cp1 cp2 cp3 cp4 cp5 cp6\n");
	for(int i = 0;i<6;i++)
	{
		printk("cp%d %d   %d   %d   %d   %d   %d\n",i+1,CM[i][0],CM[i][1],CM[i][2],CM[i][3],CM[i][4],CM[i][5]);
	}
}

void classifyAndUpdateConfusionMatrix(uint8_t* payload, int payload_len)
{
   /**************************************
   Luokittelee annetun payloadin sisältämän kiihtyvyysanturi datan
   suunnan.
   **************************************/
   if(!payload)
      return;

   // Payloadin ensimmäinen tavu sisältää suunnan
   uint8_t actual_direction = payload[0];

   uint16_t* data_ptr = (uint16_t*)(payload + 1);
   int num_measurements = (payload_len - 1) / 6;
   for(unsigned int i = 0; i < num_measurements; ++i)
   {
      uint16_t* x = data_ptr;
      uint16_t* y = x + 1;
      uint16_t* z = y + 1;

      printk("x: %d, y: %d, z: %d\n", *x, *y, *z);
      int predicted_direction = predict_one(*x, *y, *z);
      printk("predicted direction: %d\n", predicted_direction);

      CM[actual_direction][predicted_direction] += 1;
      data_ptr += 3;
   }

   printk("Classified %d measurements. Press Button 4 to sent via serial.", 
      num_measurements);
}

void resetConfusionMatrix(void)
{
	for(int i=0;i<6;i++)
	{ 
		for(int j = 0;j<6;j++)
		{
			CM[i][j]=0;
		}
	}
}

int predict_one(int x, int y, int z)
{
   // Will store predictions of each 10 decision trees, majority vote wins
   int8_t predictions[10];
   memset(predictions, -1, sizeof(predictions));

   // Loop through all decision trees
   for(unsigned int i = 0; i < 10; ++i)
   {
      // Loop through nodes until leaf node is reached
      for(unsigned int j = 0;;)
      {
         // Process leaf
         if(forest[i][j].prediction != -1)
         {
            predictions[i] = forest[i][j].prediction;
            break;
         }
         // Process branch
         else
         {
            uint16_t val = 0;
            if(forest[i][j].feature == FEATURE_X)
               val = x;
            else if(forest[i][j].feature == FEATURE_Y)
               val = y;
            else if(forest[i][j].feature == FEATURE_Z)
               val = z;

            if(val < forest[i][j].threshold)
               j = forest[i][j].left_index;
            else
               j = forest[i][j].right_index;
         }
      }
   }

   /*
   printk("predictions: %d, %d, %d, %d, %d, %d, %d, %d, %d, %d\n", 
      predictions[0], predictions[1], predictions[2], predictions[3], predictions[4],
      predictions[5], predictions[6], predictions[7], predictions[8], predictions[9]);
   */
   return max_prediction(predictions);
}

uint8_t max_prediction(int8_t predictions[10])
{
    uint8_t votes[6];
    memset(votes, 0, sizeof(votes));

    for(unsigned int i = 0; i < 10; ++i)
        ++votes[predictions[i]];

    uint8_t winning_prediction = 0;
    uint8_t max_votes = votes[0];

    for(unsigned int i = 1; i < 6; ++i)
    {
        if(votes[i] > max_votes)
        {
            max_votes = votes[i];
            winning_prediction = i;
        }
    }

    return winning_prediction;
}