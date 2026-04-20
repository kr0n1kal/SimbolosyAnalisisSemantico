SECTION .data
    fmt_str db '%s', 0
    fmt_int db '%d', 0
    fmt_float db '%f', 0
    newline db 10, 0
    temp dq 0.0
    n_2881577068128 dq 10.5
    n_2881576546576 dq 2.5

SECTION .text
    extern printf
    global _start

_start:
    push ebp
    mov ebp, esp
    sub esp, 128
    fld qword [n_2881577068128]
    fstp qword [temp]
    fld qword [temp]
    fld qword [n_2881576546576]
    fstp qword [temp]
    fld qword [temp]
    faddp
    fstp qword [temp]
    fld qword [temp]
    fstp qword [ebp-8]
    mov eax, 5
    mov [temp], eax
    mov eax, [temp]
    mov [ebp-16], eax
    fld qword [ebp-8]
    fstp qword [temp]
    fld qword [temp]
    mov eax, [ebp-16]
    mov [temp], eax
    fld qword [temp]
    fmulp
    fstp qword [temp]
    sub esp, 8
    fld qword [temp]
    fstp qword [esp]
    push fmt_float
    call printf
    add esp, 12
    push newline
    call printf
    add esp, 4

    mov esp, ebp
    pop ebp
    mov ebx, 0
    mov eax, 1
    int 80h