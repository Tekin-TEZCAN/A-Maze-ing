from mlx import Mlx
import random

def ft_close_with_esc(keyboard,param) -> None:
    if keyboard == 65307:
        param[2].mlx_loop_exit(mlx_ptr=param[0])

def ft_close_window(param) ->None:
    param[2].mlx_loop_exit(mlx_ptr=param[0])

def put_box(wall_width, wall_height,img_ptr,mlx,start_x,start_y,tile_w,tile_h):
    data_addr, bpp, size_line, format = mlx.mlx_get_data_addr(img_ptr)
    for i in range(wall_width):
        for j in range(wall_height):
                if (j == 0 or j == 1 or j == (wall_height - 1) or i == 0 or i == 1 or i == (wall_width - 1)):
                    index = ((start_y * tile_h + j) * size_line) + ((start_x * tile_w + i) * (bpp//8))
                    data_addr[index] = 255
                    data_addr[index + 1] = 255
                    data_addr[index + 2] = 255
                    data_addr[index + 3] = 255

def red_box(img_ptr,x,y,tile_w,tile_h,mlx):
    data_addr, bpp, size_line, format = mlx.mlx_get_data_addr(img_ptr)
    for i in range(tile_w):
        for j in range(tile_h):
            index = (((y * tile_h) + j) * size_line) + (((x * tile_w) + i) * (bpp // 8))
            data_addr[index] = 0
            data_addr[index + 1] = 0    
            data_addr[index + 2] = 255
            data_addr[index + 3] = 255  



def ft_generate_grid(img_ptr,mlx,config):
    width = config["WIDTH"]
    height = config["HEIGHT"]
    tile_w = config["WIN_WIDTH"] // config["WIDTH"] 
    tile_h = config["WIN_HEIGHT"] // config["HEIGHT"]
    grid = [[15 for _ in range(width + 1)] for _ in range(height + 1)]
    for i in range(width):
        for j in range(height):
            put_box(tile_w,tile_h,img_ptr,mlx,i,j,tile_w,tile_h)
    forty_two_x = 5
    forty_two_y = 5
    coordinates_of_forty_two = [
    (0, 0), (0, 1), (0, 2), 
    (1, 2), 
    (2, 2), (2, 3), (2, 4),
    (4, 0), (5, 0), (6, 0), 
    (6, 1), 
    (6, 2), (5, 2), (4, 2), 
    (4, 3), 
    (4, 4), (5, 4), (6, 4)
    ]
    for x,y in coordinates_of_forty_two:
        red_box(img_ptr,forty_two_x + x, forty_two_y + y,tile_w,tile_h,mlx)

    print(grid)
    



def ft_create_window(config)-> None:
    mlx = Mlx()
    mlx_ptr = mlx.mlx_init()
    win_ptr = mlx.mlx_new_window(mlx_ptr=mlx_ptr,width=config["WIN_WIDTH"],height=config["WIN_HEIGHT"],title="Maze")
    mlx.mlx_key_hook(win_ptr=win_ptr,
                     callback=ft_close_with_esc,
                     param=[mlx_ptr,win_ptr,mlx])
    mlx.mlx_hook(win_ptr,x_event=33,x_mask=0,callback=ft_close_window,param=[mlx_ptr,win_ptr,mlx])
    img_ptr = mlx.mlx_new_image(mlx_ptr,config["WIN_WIDTH"],config["WIN_HEIGHT"])
    ft_generate_grid(img_ptr,mlx,config)
    mlx.mlx_put_image_to_window(mlx_ptr,win_ptr,img_ptr,0,0)
    mlx.mlx_loop(mlx_ptr=mlx_ptr)
    mlx.mlx_destroy_window(mlx_ptr,win_ptr)


