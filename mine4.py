from itertools import combinations,product
from collections import deque

def open(row,column):
    if relust_list[row][column].isdecimal():
        return int(relust_list[row][column])
    else:
        A = "a"
        a = int(A)
    
def is_inside(pos,board):
    r,c = pos
    H = len(board)
    W = len(board[0])
    if 0 <= r < H and 0<= c < W:
        return True
    else:
        return False
    
def get_neighbers(pos,board):
    r,c = pos
    H = len(board)
    W = len(board[0])
    move = [[-1,0],[-1,1],[0,1],[1,1],[1,0],[1,-1],[0,-1],[-1,-1]]
    neighbers_list = []
    for vec in move:
        next_r = r + vec[0]
        next_c = c + vec[1]
        if is_inside((next_r,next_c),board):
            neighbers_list.append((next_r,next_c))
    return neighbers_list

def get_num(pos,board): #周囲8マスにある"?"の座標のsetと、"x"の座標のsetを返す
    qtn_set = set()
    bom_set = set()
    for y,x in get_neighbers(pos,board):
        if board[y][x] == "?":
            qtn_set.add((y,x))
        elif board[y][x] == "x":
            bom_set.add((y,x))
    return [qtn_set,bom_set]

def get_open(qtn):
    open_list = []
    for r,c in qtn:
        n = open(r,c)
        open_list.append((r,c,n))
    return open_list

def after_open(open_list,board,que):
    pos_list = set()
    for item in open_list:
        r = item[0]
        c = item[1]
        pos_list.add((r,c))
        pos_list.update(get_neighbers((r,c),board))
    
    desi_set = set()
    for r,c in pos_list:
        if str(board[r][c]).isdigit() and (r,c) not in que:
            desi_set.add((r,c))
    return desi_set

def is_inclusion(dic_list):
    safe = set()
    bomb = set()
    for a,b in combinations(dic_list,2):
        if a["cells"] < b["cells"]:
            small, large = a, b
        elif b["cells"] < a["cells"]:
            small, large = b, a
        else:
            continue
        diff_cells = large["cells"] - small["cells"]
        diff_bombs = large["bombs"] - small["bombs"]
        if diff_bombs == 0:
            safe.update(diff_cells)
        if diff_bombs == len(diff_cells):
            bomb.update(diff_cells)

    if len(safe) == 0 and len(bomb) == 0:
        for large in dic_list:
            childlen = [small for small in dic_list if small["cells"] < large["cells"]]
            if not childlen:
                continue

            disjoint_unions = []

            for child in childlen:
                new_unions = [child]
                for existing in disjoint_unions:
                    if child["cells"].isdisjoint(existing["cells"]):
                        new_unions.append({
                            "cells": existing["cells"] | child["cells"],
                            "bombs": existing["bombs"] + child["bombs"]
                        })
                disjoint_unions.extend(new_unions)

            for union in disjoint_unions:
                diff_cells = large["cells"] - union["cells"]
                diff_bombs = large["bombs"] - union["bombs"]
                if diff_bombs == 0:
                    safe.update(diff_cells)
                if diff_bombs == len(diff_cells):
                    bomb.update(diff_cells)

    return {"safe":safe,"bomb":bomb}

def is_intersection(dic_list):
    bomb = set()
    for a,b in combinations(dic_list,2):
        if not a["cells"].isdisjoint(b["cells"]):
            if a["bombs"] >= b["bombs"]:
                big,small = a,b
            else:
                big,small = b,a
            last_cells = big["cells"] - (a["cells"] & b["cells"])
            last_bombs = big["bombs"] - small["bombs"]
            if last_bombs == len(last_cells):
                bomb.update(last_cells)
    return {"bomb": bomb}

def safe_point_from_min_bombs(dic_list,question_pos,n):
    safe = set()
    bomb = set()
    disjoint_unions = []
    current_n = n
    for child in dic_list:
        new_unions = [child]
        for existing in disjoint_unions:
            if child["cells"].isdisjoint(existing["cells"]):
                new_unions.append({
                    "cells": existing["cells"] | child["cells"],
                    "bombs": existing["bombs"] + child["bombs"]
                })
        disjoint_unions.extend(new_unions)
    max_union = {"cells":set()}
    i = 0
    for union in disjoint_unions:
        if len(union["cells"]) > len(max_union["cells"]):
            max_union = union

    question_pos -= max_union["cells"]
    current_n -= max_union.get("bombs",0)
    
    if current_n == 0:
        safe.update(question_pos)
    if current_n == len(question_pos):
        bomb.update(question_pos)

    return {"safe":safe, "bomb":bomb}

def semi_backtrack(dic_list,n):
    search_dict = {}
    for i,item in enumerate(dic_list):
        for cell in item["cells"]:
            if cell in search_dict:
                search_dict[cell].append(i)
            else:
                search_dict[cell] = [i]

    survive_list = [()]
    questions_from_dict = set()
    for dct in dic_list:
        questions_from_dict.update(dct["cells"])
        current_list = [valve for valve in combinations(dct["cells"],dct["bombs"])]
        bombs_list = [prev + item for prev, item in product(survive_list,current_list)]
        index_of_isdict = set()
        for cell in dct["cells"]:
            index_of_isdict.update(search_dict[cell])
        current_bombs = []
        for bombs in bombs_list:
            is_just_count = True
            if len(bombs) > 1:
                bombs = set(bombs)
                for i in index_of_isdict:
                    bomb_count = len(dic_list[i]["cells"] & bombs)
                    if bomb_count > dic_list[i]["bombs"]:
                        is_just_count = False
            if is_just_count:
                if n >= len(bombs):
                    current_bombs.append(tuple(bombs))
        survive_list = current_bombs
        survive_list = list(set(survive_list))
        print(survive_list)

    survive_question = set()
    for survive in survive_list:
        survive_question.update(survive)
    
    safe = questions_from_dict - survive_question
    if survive_list:
        bomb = set(survive_list[0]).intersection(survive_list[1:])
    else:
        bomb = set(survive_list)
    
    return {"safe":safe,"bomb":bomb}

def solve_mine(board,n):
    map_list = [line.split() for line in board.splitlines()]
    H = len(map_list)
    W = len(map_list[0])
    queue = deque([(r,c) for r in range(H) for c in range(W) if str(map_list[r][c]).isdigit()])
    in_queue = set(queue)
    while True:
        while queue:
            r,c = queue.popleft()
            if not str(map_list[r][c]).isdigit():
                continue
            in_queue.remove((r,c))
            N = int(map_list[r][c])
            qtn, bom = get_num((r,c),map_list)
            if len(qtn) == 0:
                continue
            if len(bom) == N:
                open_list = get_open(qtn)
                for y,x,number in open_list:
                    map_list[y][x] = number
                degi_list = after_open(open_list,map_list,in_queue)
                queue.extend(degi_list)
                in_queue.update(degi_list)
            elif len(qtn | bom) == N:
                for y,x in qtn:
                    map_list[y][x] = "x"
                    n -= 1
                degi_list = after_open(qtn,map_list,in_queue)
                queue.extend(degi_list)
                in_queue.update(degi_list)
        
        all_num_pos = [(r,c) for r in range(H) for c in range(W) if str(map_list[r][c]).isdigit()]
        num_dict = []
        for r,c in all_num_pos:
            qtn_set,bom_set = get_num((r,c),map_list)
            if qtn_set:
                for dict in num_dict:
                    if qtn_set == dict["cells"]:
                        continue
                num_dict.append({
                    "cells": qtn_set,
                    "bombs": int(map_list[r][c]) - len(bom_set)
                })

        results = is_inclusion(num_dict)

        open_list = get_open(results["safe"])
        for y,x,number in open_list:
            map_list[y][x] = number
        degi_list = after_open(open_list,map_list,in_queue)
        queue.extend(degi_list)
        in_queue.update(degi_list)

        for y,x in results["bomb"]:
            map_list[y][x] = "x"
            n -= 1
        degi_list = after_open(results["bomb"],map_list,in_queue)
        queue.extend(degi_list)
        in_queue.update(degi_list)
        print("is_inclusion")

        if len(results["safe"]) == 0 and len(results["bomb"]) == 0:
            results = is_intersection(num_dict)

            for y,x in results["bomb"]:
                map_list[y][x] = "x"
                n -= 1
            degi_list = after_open(results["bomb"],map_list,in_queue)
            queue.extend(degi_list)
            in_queue.update(degi_list)
            print("is_intersection")

            if len(results["bomb"]) == 0:
                all_question_pos = {(r,c) for r in range(H) for c in range(W) if map_list[r][c] == "?"}
                results = safe_point_from_min_bombs(num_dict,all_question_pos,n)

                open_list = get_open(results["safe"])
                for y,x,number in open_list:
                    map_list[y][x] = number
                degi_list = after_open(open_list,map_list,in_queue)
                queue.extend(degi_list)
                in_queue.update(degi_list)

                for y,x in results["bomb"]:
                    map_list[y][x] = "x"
                    n -= 1
                degi_list = after_open(results["bomb"],map_list,in_queue)
                queue.extend(degi_list)
                in_queue.update(degi_list)
                print("safepointfromminbombs")

                if len(results["safe"]) == 0 and len(results["bomb"]) == 0:
                    results = semi_backtrack(num_dict,n)

                    open_list = get_open(results["safe"])
                    for y,x,number in open_list:
                        map_list[y][x] = number
                    degi_list = after_open(open_list,map_list,in_queue)
                    queue.extend(degi_list)
                    in_queue.update(degi_list)

                    for y,x in results["bomb"]:
                        map_list[y][x] = "x"
                        n -= 1
                    degi_list = after_open(results["bomb"],map_list,in_queue)
                    queue.extend(degi_list)
                    in_queue.update(degi_list)
                    print("semi_backtrack")

                    if len(results["safe"]) == 0 and len(results["bomb"]) == 0:
                        break

    if n != 0:
        output = "\n".join(" ".join(map(str,row)) for row in map_list)
        print(output)
        return "?"    
    else:
        output = "\n".join(" ".join(map(str,row)) for row in map_list)
        return output
    









gamemap = """
? ? ? ? 0 0 0 0 0 0 0 0 ? ? ? 0 0 0 0 0 0 ? ? ? ? ? ?
? ? ? ? 0 0 0 0 0 0 0 0 ? ? ? 0 0 0 ? ? ? ? ? ? ? ? ?
? ? ? ? 0 0 ? ? ? 0 0 0 0 0 0 0 0 0 ? ? ? ? ? ? 0 0 0
0 ? ? ? ? ? ? ? ? ? 0 0 0 0 0 0 0 0 ? ? ? ? ? ? 0 0 0
0 ? ? ? ? ? ? ? ? ? 0 0 0 0 0 0 0 0 0 ? ? ? ? ? 0 0 0
""".strip()

result = """
1 2 x 1 0 0 0 0 0 0 0 0 1 x 1 0 0 0 0 0 0 1 1 1 1 x 1
1 x 2 1 0 0 0 0 0 0 0 0 1 1 1 0 0 0 1 1 1 1 x 1 1 1 1
1 2 2 1 0 0 1 1 1 0 0 0 0 0 0 0 0 0 1 x 2 2 1 1 0 0 0
0 1 x 2 1 2 2 x 2 1 0 0 0 0 0 0 0 0 1 3 x 3 1 1 0 0 0
0 1 1 2 x 2 x 3 x 1 0 0 0 0 0 0 0 0 0 2 x 3 x 1 0 0 0
""".strip()

relust_list = [line.split() for line in result.splitlines()]
print(solve_mine(gamemap,14))
print(result)

