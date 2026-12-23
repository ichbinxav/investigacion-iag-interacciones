// libc++ moderno quito char_traits<unsigned char>; se repone para compilar sin tocar el original.
#pragma once
#include <string>
#include <cstring>
#ifdef _LIBCPP_VERSION
template<> struct std::char_traits<unsigned char>{
 using char_type=unsigned char;using int_type=int;using off_type=std::streamoff;using pos_type=std::streampos;using state_type=std::mbstate_t;using comparison_category=std::strong_ordering;
 static void assign(char_type&a,const char_type&b)noexcept{a=b;} static bool eq(char_type a,char_type b)noexcept{return a==b;} static bool lt(char_type a,char_type b)noexcept{return a<b;}
 static int compare(const char_type*a,const char_type*b,size_t n){return n?memcmp(a,b,n):0;} static size_t length(const char_type*s){size_t n=0;while(s[n])n++;return n;}
 static const char_type*find(const char_type*s,size_t n,const char_type&a){return n?(const char_type*)memchr(s,a,n):nullptr;}
 static char_type*move(char_type*a,const char_type*b,size_t n){return n?(char_type*)memmove(a,b,n):a;} static char_type*copy(char_type*a,const char_type*b,size_t n){return n?(char_type*)memcpy(a,b,n):a;}
 static char_type*assign(char_type*s,size_t n,char_type a){memset(s,a,n);return s;} static int_type not_eof(int_type c)noexcept{return c==-1?0:c;}
 static char_type to_char_type(int_type c)noexcept{return (char_type)c;} static int_type to_int_type(char_type c)noexcept{return c;} static bool eq_int_type(int_type a,int_type b)noexcept{return a==b;} static int_type eof()noexcept{return -1;}
};
#endif
