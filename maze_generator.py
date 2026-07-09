import sys
from mlx import Mlx
import os

def close_with_esc(keyboard,param) -> None:
    if keyboard == 65307:
        param[2].mlx_loop_exit(mlx_ptr=param[0])

def close_window(param) ->None:
    param[2].mlx_loop_exit(mlx_ptr=param[0])

    

def create_window()-> None:
    mlx = Mlx()
    mlx_ptr = mlx.mlx_init()
    win_ptr = mlx.mlx_new_window(mlx_ptr=mlx_ptr,width=500,height=500,title="Maze")
    mlx.mlx_key_hook(win_ptr=win_ptr,
                     callback=close_with_esc,
                     param=[mlx_ptr,win_ptr,mlx])
    mlx.mlx_hook(win_ptr,x_event=33,x_mask=0,callback=close_window,param=[mlx_ptr,win_ptr,mlx])
    mlx.mlx_loop(mlx_ptr=mlx_ptr)
    mlx.mlx_destroy_window(mlx_ptr,win_ptr)



def main() -> None:
    create_window()
   
    
    
if __name__ == "__main__":
    main()