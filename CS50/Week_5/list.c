#include <stdio.h>
#include <stdlib.h>

void get_int(int *n);

typedef struct node
{
    int number;
    struct node *next;
} node;

int main()
{
    node *list = NULL;
    for(int i = 0; i < 5; i++)
    {
        node *n = malloc(sizeof(node));

    }

    return 0;
}

void get_int(int *n)
{
    printf("Enter a number: ");
    scanf("%d", n);
}