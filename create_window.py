from mlx import Mlx
import random

def ft_close_with_esc(keyboard,param) -> None:
    if keyboard == 65307:
        param[2].mlx_loop_exit(mlx_ptr=param[0])

def ft_close_window(param) ->None:
    param[2].mlx_loop_exit(mlx_ptr=param[0])

def put_box(wall_width, wall_height,img_ptr,mlx):
    data_addr, bpp, size_line, format = mlx.mlx_get_data_addr(img_ptr)
    for i in range(wall_width):
        for j in range(wall_height):
            index = (j * size_line) + (i * (bpp//8))
            data_addr[index] = 255
            data_addr[index + 1] = 255
            data_addr[index + 2] = 255
            data_addr[index + 3] = 255

def ft_generate_grid(img_ptr,mlx):
    put_box(1*50,1*50,img_ptr,mlx)
    



def ft_create_window(config)-> None:
    mlx = Mlx()
    mlx_ptr = mlx.mlx_init()
    win_ptr = mlx.mlx_new_window(mlx_ptr=mlx_ptr,width=config["WIN_WIDTH"],height=config["WIN_HEIGHT"],title="Maze")
    mlx.mlx_key_hook(win_ptr=win_ptr,
                     callback=ft_close_with_esc,
                     param=[mlx_ptr,win_ptr,mlx])
    mlx.mlx_hook(win_ptr,x_event=33,x_mask=0,callback=ft_close_window,param=[mlx_ptr,win_ptr,mlx])
    img_ptr = mlx.mlx_new_image(mlx_ptr,config["WIN_WIDTH"],config["WIN_HEIGHT"])
    ft_generate_grid(img_ptr,mlx)
    mlx.mlx_put_image_to_window(mlx_ptr,win_ptr,img_ptr,0,0)
    mlx.mlx_loop(mlx_ptr=mlx_ptr)
    mlx.mlx_destroy_window(mlx_ptr,win_ptr)


