var rg=Object.defineProperty;var og=(t,e,n)=>e in t?rg(t,e,{enumerable:!0,configurable:!0,writable:!0,value:n}):t[e]=n;var Gi=(t,e,n)=>(og(t,typeof e!="symbol"?e+"":e,n),n);(function(){const e=document.createElement("link").relList;if(e&&e.supports&&e.supports("modulepreload"))return;for(const s of document.querySelectorAll('link[rel="modulepreload"]'))i(s);new MutationObserver(s=>{for(const r of s)if(r.type==="childList")for(const o of r.addedNodes)o.tagName==="LINK"&&o.rel==="modulepreload"&&i(o)}).observe(document,{childList:!0,subtree:!0});function n(s){const r={};return s.integrity&&(r.integrity=s.integrity),s.referrerPolicy&&(r.referrerPolicy=s.referrerPolicy),s.crossOrigin==="use-credentials"?r.credentials="include":s.crossOrigin==="anonymous"?r.credentials="omit":r.credentials="same-origin",r}function i(s){if(s.ep)return;s.ep=!0;const r=n(s);fetch(s.href,r)}})();/**
* @vue/shared v3.5.33
* (c) 2018-present Yuxi (Evan) You and Vue contributors
* @license MIT
**/function du(t){const e=Object.create(null);for(const n of t.split(","))e[n]=1;return n=>n in e}const It={},rr=[],kn=()=>{},Th=()=>!1,wa=t=>t.charCodeAt(0)===111&&t.charCodeAt(1)===110&&(t.charCodeAt(2)>122||t.charCodeAt(2)<97),Ca=t=>t.startsWith("onUpdate:"),Vt=Object.assign,fu=(t,e)=>{const n=t.indexOf(e);n>-1&&t.splice(n,1)},ag=Object.prototype.hasOwnProperty,yt=(t,e)=>ag.call(t,e),Qe=Array.isArray,or=t=>vo(t)==="[object Map]",yr=t=>vo(t)==="[object Set]",ld=t=>vo(t)==="[object Date]",st=t=>typeof t=="function",Ut=t=>typeof t=="string",Cn=t=>typeof t=="symbol",Et=t=>t!==null&&typeof t=="object",Ah=t=>(Et(t)||st(t))&&st(t.then)&&st(t.catch),wh=Object.prototype.toString,vo=t=>wh.call(t),lg=t=>vo(t).slice(8,-1),Ch=t=>vo(t)==="[object Object]",Ra=t=>Ut(t)&&t!=="NaN"&&t[0]!=="-"&&""+parseInt(t,10)===t,$r=du(",key,ref,ref_for,ref_key,onVnodeBeforeMount,onVnodeMounted,onVnodeBeforeUpdate,onVnodeUpdated,onVnodeBeforeUnmount,onVnodeUnmounted"),Pa=t=>{const e=Object.create(null);return n=>e[n]||(e[n]=t(n))},cg=/-\w/g,gn=Pa(t=>t.replace(cg,e=>e.slice(1).toUpperCase())),ug=/\B([A-Z])/g,cs=Pa(t=>t.replace(ug,"-$1").toLowerCase()),Ia=Pa(t=>t.charAt(0).toUpperCase()+t.slice(1)),Qa=Pa(t=>t?`on${Ia(t)}`:""),si=(t,e)=>!Object.is(t,e),Qo=(t,...e)=>{for(let n=0;n<t.length;n++)t[n](...e)},Rh=(t,e,n,i=!1)=>{Object.defineProperty(t,e,{configurable:!0,enumerable:!1,writable:i,value:n})},La=t=>{const e=parseFloat(t);return isNaN(e)?t:e},dg=t=>{const e=Ut(t)?Number(t):NaN;return isNaN(e)?t:e};let cd;const Da=()=>cd||(cd=typeof globalThis<"u"?globalThis:typeof self<"u"?self:typeof window<"u"?window:typeof global<"u"?global:{});function Ci(t){if(Qe(t)){const e={};for(let n=0;n<t.length;n++){const i=t[n],s=Ut(i)?mg(i):Ci(i);if(s)for(const r in s)e[r]=s[r]}return e}else if(Ut(t)||Et(t))return t}const fg=/;(?![^(]*\))/g,hg=/:([^]+)/,pg=/\/\*[^]*?\*\//g;function mg(t){const e={};return t.replace(pg,"").split(fg).forEach(n=>{if(n){const i=n.split(hg);i.length>1&&(e[i[0].trim()]=i[1].trim())}}),e}function Ge(t){let e="";if(Ut(t))e=t;else if(Qe(t))for(let n=0;n<t.length;n++){const i=Ge(t[n]);i&&(e+=i+" ")}else if(Et(t))for(const n in t)t[n]&&(e+=n+" ");return e.trim()}const gg="itemscope,allowfullscreen,formnovalidate,ismap,nomodule,novalidate,readonly",_g=du(gg);function Ph(t){return!!t||t===""}function vg(t,e){if(t.length!==e.length)return!1;let n=!0;for(let i=0;n&&i<t.length;i++)n=br(t[i],e[i]);return n}function br(t,e){if(t===e)return!0;let n=ld(t),i=ld(e);if(n||i)return n&&i?t.getTime()===e.getTime():!1;if(n=Cn(t),i=Cn(e),n||i)return t===e;if(n=Qe(t),i=Qe(e),n||i)return n&&i?vg(t,e):!1;if(n=Et(t),i=Et(e),n||i){if(!n||!i)return!1;const s=Object.keys(t).length,r=Object.keys(e).length;if(s!==r)return!1;for(const o in t){const a=t.hasOwnProperty(o),l=e.hasOwnProperty(o);if(a&&!l||!a&&l||!br(t[o],e[o]))return!1}}return String(t)===String(e)}function hu(t,e){return t.findIndex(n=>br(n,e))}const Ih=t=>!!(t&&t.__v_isRef===!0),le=t=>Ut(t)?t:t==null?"":Qe(t)||Et(t)&&(t.toString===wh||!st(t.toString))?Ih(t)?le(t.value):JSON.stringify(t,Lh,2):String(t),Lh=(t,e)=>Ih(e)?Lh(t,e.value):or(e)?{[`Map(${e.size})`]:[...e.entries()].reduce((n,[i,s],r)=>(n[el(i,r)+" =>"]=s,n),{})}:yr(e)?{[`Set(${e.size})`]:[...e.values()].map(n=>el(n))}:Cn(e)?el(e):Et(e)&&!Qe(e)&&!Ch(e)?String(e):e,el=(t,e="")=>{var n;return Cn(t)?`Symbol(${(n=t.description)!=null?n:e})`:t};/**
* @vue/reactivity v3.5.33
* (c) 2018-present Yuxi (Evan) You and Vue contributors
* @license MIT
**/let Zt;class Dh{constructor(e=!1){this.detached=e,this._active=!0,this._on=0,this.effects=[],this.cleanups=[],this._isPaused=!1,this.__v_skip=!0,this.parent=Zt,!e&&Zt&&(this.index=(Zt.scopes||(Zt.scopes=[])).push(this)-1)}get active(){return this._active}pause(){if(this._active){this._isPaused=!0;let e,n;if(this.scopes)for(e=0,n=this.scopes.length;e<n;e++)this.scopes[e].pause();for(e=0,n=this.effects.length;e<n;e++)this.effects[e].pause()}}resume(){if(this._active&&this._isPaused){this._isPaused=!1;let e,n;if(this.scopes)for(e=0,n=this.scopes.length;e<n;e++)this.scopes[e].resume();for(e=0,n=this.effects.length;e<n;e++)this.effects[e].resume()}}run(e){if(this._active){const n=Zt;try{return Zt=this,e()}finally{Zt=n}}}on(){++this._on===1&&(this.prevScope=Zt,Zt=this)}off(){if(this._on>0&&--this._on===0){if(Zt===this)Zt=this.prevScope;else{let e=Zt;for(;e;){if(e.prevScope===this){e.prevScope=this.prevScope;break}e=e.prevScope}}this.prevScope=void 0}}stop(e){if(this._active){this._active=!1;let n,i;for(n=0,i=this.effects.length;n<i;n++)this.effects[n].stop();for(this.effects.length=0,n=0,i=this.cleanups.length;n<i;n++)this.cleanups[n]();if(this.cleanups.length=0,this.scopes){for(n=0,i=this.scopes.length;n<i;n++)this.scopes[n].stop(!0);this.scopes.length=0}if(!this.detached&&this.parent&&!e){const s=this.parent.scopes.pop();s&&s!==this&&(this.parent.scopes[this.index]=s,s.index=this.index)}this.parent=void 0}}}function Nh(t){return new Dh(t)}function Uh(){return Zt}function xg(t,e=!1){Zt&&Zt.cleanups.push(t)}let Dt;const tl=new WeakSet;class Fh{constructor(e){this.fn=e,this.deps=void 0,this.depsTail=void 0,this.flags=5,this.next=void 0,this.cleanup=void 0,this.scheduler=void 0,Zt&&Zt.active&&Zt.effects.push(this)}pause(){this.flags|=64}resume(){this.flags&64&&(this.flags&=-65,tl.has(this)&&(tl.delete(this),this.trigger()))}notify(){this.flags&2&&!(this.flags&32)||this.flags&8||Bh(this)}run(){if(!(this.flags&1))return this.fn();this.flags|=2,ud(this),kh(this);const e=Dt,n=Vn;Dt=this,Vn=!0;try{return this.fn()}finally{Vh(this),Dt=e,Vn=n,this.flags&=-3}}stop(){if(this.flags&1){for(let e=this.deps;e;e=e.nextDep)gu(e);this.deps=this.depsTail=void 0,ud(this),this.onStop&&this.onStop(),this.flags&=-2}}trigger(){this.flags&64?tl.add(this):this.scheduler?this.scheduler():this.runIfDirty()}runIfDirty(){Jl(this)&&this.run()}get dirty(){return Jl(this)}}let Oh=0,Xr,qr;function Bh(t,e=!1){if(t.flags|=8,e){t.next=qr,qr=t;return}t.next=Xr,Xr=t}function pu(){Oh++}function mu(){if(--Oh>0)return;if(qr){let e=qr;for(qr=void 0;e;){const n=e.next;e.next=void 0,e.flags&=-9,e=n}}let t;for(;Xr;){let e=Xr;for(Xr=void 0;e;){const n=e.next;if(e.next=void 0,e.flags&=-9,e.flags&1)try{e.trigger()}catch(i){t||(t=i)}e=n}}if(t)throw t}function kh(t){for(let e=t.deps;e;e=e.nextDep)e.version=-1,e.prevActiveLink=e.dep.activeLink,e.dep.activeLink=e}function Vh(t){let e,n=t.depsTail,i=n;for(;i;){const s=i.prevDep;i.version===-1?(i===n&&(n=s),gu(i),Sg(i)):e=i,i.dep.activeLink=i.prevActiveLink,i.prevActiveLink=void 0,i=s}t.deps=e,t.depsTail=n}function Jl(t){for(let e=t.deps;e;e=e.nextDep)if(e.dep.version!==e.version||e.dep.computed&&(zh(e.dep.computed)||e.dep.version!==e.version))return!0;return!!t._dirty}function zh(t){if(t.flags&4&&!(t.flags&16)||(t.flags&=-17,t.globalVersion===io)||(t.globalVersion=io,!t.isSSR&&t.flags&128&&(!t.deps&&!t._dirty||!Jl(t))))return;t.flags|=2;const e=t.dep,n=Dt,i=Vn;Dt=t,Vn=!0;try{kh(t);const s=t.fn(t._value);(e.version===0||si(s,t._value))&&(t.flags|=128,t._value=s,e.version++)}catch(s){throw e.version++,s}finally{Dt=n,Vn=i,Vh(t),t.flags&=-3}}function gu(t,e=!1){const{dep:n,prevSub:i,nextSub:s}=t;if(i&&(i.nextSub=s,t.prevSub=void 0),s&&(s.prevSub=i,t.nextSub=void 0),n.subs===t&&(n.subs=i,!i&&n.computed)){n.computed.flags&=-5;for(let r=n.computed.deps;r;r=r.nextDep)gu(r,!0)}!e&&!--n.sc&&n.map&&n.map.delete(n.key)}function Sg(t){const{prevDep:e,nextDep:n}=t;e&&(e.nextDep=n,t.prevDep=void 0),n&&(n.prevDep=e,t.nextDep=void 0)}let Vn=!0;const Gh=[];function Di(){Gh.push(Vn),Vn=!1}function Ni(){const t=Gh.pop();Vn=t===void 0?!0:t}function ud(t){const{cleanup:e}=t;if(t.cleanup=void 0,e){const n=Dt;Dt=void 0;try{e()}finally{Dt=n}}}let io=0;class Mg{constructor(e,n){this.sub=e,this.dep=n,this.version=n.version,this.nextDep=this.prevDep=this.nextSub=this.prevSub=this.prevActiveLink=void 0}}class _u{constructor(e){this.computed=e,this.version=0,this.activeLink=void 0,this.subs=void 0,this.map=void 0,this.key=void 0,this.sc=0,this.__v_skip=!0}track(e){if(!Dt||!Vn||Dt===this.computed)return;let n=this.activeLink;if(n===void 0||n.sub!==Dt)n=this.activeLink=new Mg(Dt,this),Dt.deps?(n.prevDep=Dt.depsTail,Dt.depsTail.nextDep=n,Dt.depsTail=n):Dt.deps=Dt.depsTail=n,Hh(n);else if(n.version===-1&&(n.version=this.version,n.nextDep)){const i=n.nextDep;i.prevDep=n.prevDep,n.prevDep&&(n.prevDep.nextDep=i),n.prevDep=Dt.depsTail,n.nextDep=void 0,Dt.depsTail.nextDep=n,Dt.depsTail=n,Dt.deps===n&&(Dt.deps=i)}return n}trigger(e){this.version++,io++,this.notify(e)}notify(e){pu();try{for(let n=this.subs;n;n=n.prevSub)n.sub.notify()&&n.sub.dep.notify()}finally{mu()}}}function Hh(t){if(t.dep.sc++,t.sub.flags&4){const e=t.dep.computed;if(e&&!t.dep.subs){e.flags|=20;for(let i=e.deps;i;i=i.nextDep)Hh(i)}const n=t.dep.subs;n!==t&&(t.prevSub=n,n&&(n.nextSub=t)),t.dep.subs=t}}const ua=new WeakMap,Cs=Symbol(""),Ql=Symbol(""),so=Symbol("");function rn(t,e,n){if(Vn&&Dt){let i=ua.get(t);i||ua.set(t,i=new Map);let s=i.get(n);s||(i.set(n,s=new _u),s.map=i,s.key=n),s.track()}}function bi(t,e,n,i,s,r){const o=ua.get(t);if(!o){io++;return}const a=l=>{l&&l.trigger()};if(pu(),e==="clear")o.forEach(a);else{const l=Qe(t),c=l&&Ra(n);if(l&&n==="length"){const u=Number(i);o.forEach((f,d)=>{(d==="length"||d===so||!Cn(d)&&d>=u)&&a(f)})}else switch((n!==void 0||o.has(void 0))&&a(o.get(n)),c&&a(o.get(so)),e){case"add":l?c&&a(o.get("length")):(a(o.get(Cs)),or(t)&&a(o.get(Ql)));break;case"delete":l||(a(o.get(Cs)),or(t)&&a(o.get(Ql)));break;case"set":or(t)&&a(o.get(Cs));break}}mu()}function yg(t,e){const n=ua.get(t);return n&&n.get(e)}function Bs(t){const e=pt(t);return e===t?e:(rn(e,"iterate",so),wn(t)?e:e.map(Gn))}function Na(t){return rn(t=pt(t),"iterate",so),t}function ti(t,e){return Ui(t)?hr(Ri(t)?Gn(e):e):Gn(e)}const bg={__proto__:null,[Symbol.iterator](){return nl(this,Symbol.iterator,t=>ti(this,t))},concat(...t){return Bs(this).concat(...t.map(e=>Qe(e)?Bs(e):e))},entries(){return nl(this,"entries",t=>(t[1]=ti(this,t[1]),t))},every(t,e){return pi(this,"every",t,e,void 0,arguments)},filter(t,e){return pi(this,"filter",t,e,n=>n.map(i=>ti(this,i)),arguments)},find(t,e){return pi(this,"find",t,e,n=>ti(this,n),arguments)},findIndex(t,e){return pi(this,"findIndex",t,e,void 0,arguments)},findLast(t,e){return pi(this,"findLast",t,e,n=>ti(this,n),arguments)},findLastIndex(t,e){return pi(this,"findLastIndex",t,e,void 0,arguments)},forEach(t,e){return pi(this,"forEach",t,e,void 0,arguments)},includes(...t){return il(this,"includes",t)},indexOf(...t){return il(this,"indexOf",t)},join(t){return Bs(this).join(t)},lastIndexOf(...t){return il(this,"lastIndexOf",t)},map(t,e){return pi(this,"map",t,e,void 0,arguments)},pop(){return Cr(this,"pop")},push(...t){return Cr(this,"push",t)},reduce(t,...e){return dd(this,"reduce",t,e)},reduceRight(t,...e){return dd(this,"reduceRight",t,e)},shift(){return Cr(this,"shift")},some(t,e){return pi(this,"some",t,e,void 0,arguments)},splice(...t){return Cr(this,"splice",t)},toReversed(){return Bs(this).toReversed()},toSorted(t){return Bs(this).toSorted(t)},toSpliced(...t){return Bs(this).toSpliced(...t)},unshift(...t){return Cr(this,"unshift",t)},values(){return nl(this,"values",t=>ti(this,t))}};function nl(t,e,n){const i=Na(t),s=i[e]();return i!==t&&!wn(t)&&(s._next=s.next,s.next=()=>{const r=s._next();return r.done||(r.value=n(r.value)),r}),s}const Eg=Array.prototype;function pi(t,e,n,i,s,r){const o=Na(t),a=o!==t&&!wn(t),l=o[e];if(l!==Eg[e]){const f=l.apply(t,r);return a?Gn(f):f}let c=n;o!==t&&(a?c=function(f,d){return n.call(this,ti(t,f),d,t)}:n.length>2&&(c=function(f,d){return n.call(this,f,d,t)}));const u=l.call(o,c,i);return a&&s?s(u):u}function dd(t,e,n,i){const s=Na(t),r=s!==t&&!wn(t);let o=n,a=!1;s!==t&&(r?(a=i.length===0,o=function(c,u,f){return a&&(a=!1,c=ti(t,c)),n.call(this,c,ti(t,u),f,t)}):n.length>3&&(o=function(c,u,f){return n.call(this,c,u,f,t)}));const l=s[e](o,...i);return a?ti(t,l):l}function il(t,e,n){const i=pt(t);rn(i,"iterate",so);const s=i[e](...n);return(s===-1||s===!1)&&Ua(n[0])?(n[0]=pt(n[0]),i[e](...n)):s}function Cr(t,e,n=[]){Di(),pu();const i=pt(t)[e].apply(t,n);return mu(),Ni(),i}const Tg=du("__proto__,__v_isRef,__isVue"),Wh=new Set(Object.getOwnPropertyNames(Symbol).filter(t=>t!=="arguments"&&t!=="caller").map(t=>Symbol[t]).filter(Cn));function Ag(t){Cn(t)||(t=String(t));const e=pt(this);return rn(e,"has",t),e.hasOwnProperty(t)}class $h{constructor(e=!1,n=!1){this._isReadonly=e,this._isShallow=n}get(e,n,i){if(n==="__v_skip")return e.__v_skip;const s=this._isReadonly,r=this._isShallow;if(n==="__v_isReactive")return!s;if(n==="__v_isReadonly")return s;if(n==="__v_isShallow")return r;if(n==="__v_raw")return i===(s?r?Fg:jh:r?Yh:qh).get(e)||Object.getPrototypeOf(e)===Object.getPrototypeOf(i)?e:void 0;const o=Qe(e);if(!s){let l;if(o&&(l=bg[n]))return l;if(n==="hasOwnProperty")return Ag}const a=Reflect.get(e,n,kt(e)?e:i);if((Cn(n)?Wh.has(n):Tg(n))||(s||rn(e,"get",n),r))return a;if(kt(a)){const l=o&&Ra(n)?a:a.value;return s&&Et(l)?tc(l):l}return Et(a)?s?tc(a):xo(a):a}}class Xh extends $h{constructor(e=!1){super(!1,e)}set(e,n,i,s){let r=e[n];const o=Qe(e)&&Ra(n);if(!this._isShallow){const c=Ui(r);if(!wn(i)&&!Ui(i)&&(r=pt(r),i=pt(i)),!o&&kt(r)&&!kt(i))return c||(r.value=i),!0}const a=o?Number(n)<e.length:yt(e,n),l=Reflect.set(e,n,i,kt(e)?e:s);return e===pt(s)&&(a?si(i,r)&&bi(e,"set",n,i):bi(e,"add",n,i)),l}deleteProperty(e,n){const i=yt(e,n);e[n];const s=Reflect.deleteProperty(e,n);return s&&i&&bi(e,"delete",n,void 0),s}has(e,n){const i=Reflect.has(e,n);return(!Cn(n)||!Wh.has(n))&&rn(e,"has",n),i}ownKeys(e){return rn(e,"iterate",Qe(e)?"length":Cs),Reflect.ownKeys(e)}}class wg extends $h{constructor(e=!1){super(!0,e)}set(e,n){return!0}deleteProperty(e,n){return!0}}const Cg=new Xh,Rg=new wg,Pg=new Xh(!0);const ec=t=>t,wo=t=>Reflect.getPrototypeOf(t);function Ig(t,e,n){return function(...i){const s=this.__v_raw,r=pt(s),o=or(r),a=t==="entries"||t===Symbol.iterator&&o,l=t==="keys"&&o,c=s[t](...i),u=n?ec:e?hr:Gn;return!e&&rn(r,"iterate",l?Ql:Cs),Vt(Object.create(c),{next(){const{value:f,done:d}=c.next();return d?{value:f,done:d}:{value:a?[u(f[0]),u(f[1])]:u(f),done:d}}})}}function Co(t){return function(...e){return t==="delete"?!1:t==="clear"?void 0:this}}function Lg(t,e){const n={get(s){const r=this.__v_raw,o=pt(r),a=pt(s);t||(si(s,a)&&rn(o,"get",s),rn(o,"get",a));const{has:l}=wo(o),c=e?ec:t?hr:Gn;if(l.call(o,s))return c(r.get(s));if(l.call(o,a))return c(r.get(a));r!==o&&r.get(s)},get size(){const s=this.__v_raw;return!t&&rn(pt(s),"iterate",Cs),s.size},has(s){const r=this.__v_raw,o=pt(r),a=pt(s);return t||(si(s,a)&&rn(o,"has",s),rn(o,"has",a)),s===a?r.has(s):r.has(s)||r.has(a)},forEach(s,r){const o=this,a=o.__v_raw,l=pt(a),c=e?ec:t?hr:Gn;return!t&&rn(l,"iterate",Cs),a.forEach((u,f)=>s.call(r,c(u),c(f),o))}};return Vt(n,t?{add:Co("add"),set:Co("set"),delete:Co("delete"),clear:Co("clear")}:{add(s){const r=pt(this),o=wo(r),a=pt(s),l=!e&&!wn(s)&&!Ui(s)?a:s;return o.has.call(r,l)||si(s,l)&&o.has.call(r,s)||si(a,l)&&o.has.call(r,a)||(r.add(l),bi(r,"add",l,l)),this},set(s,r){!e&&!wn(r)&&!Ui(r)&&(r=pt(r));const o=pt(this),{has:a,get:l}=wo(o);let c=a.call(o,s);c||(s=pt(s),c=a.call(o,s));const u=l.call(o,s);return o.set(s,r),c?si(r,u)&&bi(o,"set",s,r):bi(o,"add",s,r),this},delete(s){const r=pt(this),{has:o,get:a}=wo(r);let l=o.call(r,s);l||(s=pt(s),l=o.call(r,s)),a&&a.call(r,s);const c=r.delete(s);return l&&bi(r,"delete",s,void 0),c},clear(){const s=pt(this),r=s.size!==0,o=s.clear();return r&&bi(s,"clear",void 0,void 0),o}}),["keys","values","entries",Symbol.iterator].forEach(s=>{n[s]=Ig(s,t,e)}),n}function vu(t,e){const n=Lg(t,e);return(i,s,r)=>s==="__v_isReactive"?!t:s==="__v_isReadonly"?t:s==="__v_raw"?i:Reflect.get(yt(n,s)&&s in i?n:i,s,r)}const Dg={get:vu(!1,!1)},Ng={get:vu(!1,!0)},Ug={get:vu(!0,!1)};const qh=new WeakMap,Yh=new WeakMap,jh=new WeakMap,Fg=new WeakMap;function Og(t){switch(t){case"Object":case"Array":return 1;case"Map":case"Set":case"WeakMap":case"WeakSet":return 2;default:return 0}}function Bg(t){return t.__v_skip||!Object.isExtensible(t)?0:Og(lg(t))}function xo(t){return Ui(t)?t:xu(t,!1,Cg,Dg,qh)}function Kh(t){return xu(t,!1,Pg,Ng,Yh)}function tc(t){return xu(t,!0,Rg,Ug,jh)}function xu(t,e,n,i,s){if(!Et(t)||t.__v_raw&&!(e&&t.__v_isReactive))return t;const r=Bg(t);if(r===0)return t;const o=s.get(t);if(o)return o;const a=new Proxy(t,r===2?i:n);return s.set(t,a),a}function Ri(t){return Ui(t)?Ri(t.__v_raw):!!(t&&t.__v_isReactive)}function Ui(t){return!!(t&&t.__v_isReadonly)}function wn(t){return!!(t&&t.__v_isShallow)}function Ua(t){return t?!!t.__v_raw:!1}function pt(t){const e=t&&t.__v_raw;return e?pt(e):t}function Su(t){return!yt(t,"__v_skip")&&Object.isExtensible(t)&&Rh(t,"__v_skip",!0),t}const Gn=t=>Et(t)?xo(t):t,hr=t=>Et(t)?tc(t):t;function kt(t){return t?t.__v_isRef===!0:!1}function Ie(t){return Zh(t,!1)}function kg(t){return Zh(t,!0)}function Zh(t,e){return kt(t)?t:new Vg(t,e)}class Vg{constructor(e,n){this.dep=new _u,this.__v_isRef=!0,this.__v_isShallow=!1,this._rawValue=n?e:pt(e),this._value=n?e:Gn(e),this.__v_isShallow=n}get value(){return this.dep.track(),this._value}set value(e){const n=this._rawValue,i=this.__v_isShallow||wn(e)||Ui(e);e=i?e:pt(e),si(e,n)&&(this._rawValue=e,this._value=i?e:Gn(e),this.dep.trigger())}}function B(t){return kt(t)?t.value:t}const zg={get:(t,e,n)=>e==="__v_raw"?t:B(Reflect.get(t,e,n)),set:(t,e,n,i)=>{const s=t[e];return kt(s)&&!kt(n)?(s.value=n,!0):Reflect.set(t,e,n,i)}};function Jh(t){return Ri(t)?t:new Proxy(t,zg)}function Gg(t){const e=Qe(t)?new Array(t.length):{};for(const n in t)e[n]=Wg(t,n);return e}class Hg{constructor(e,n,i){this._object=e,this._defaultValue=i,this.__v_isRef=!0,this._value=void 0,this._key=Cn(n)?n:String(n),this._raw=pt(e);let s=!0,r=e;if(!Qe(e)||Cn(this._key)||!Ra(this._key))do s=!Ua(r)||wn(r);while(s&&(r=r.__v_raw));this._shallow=s}get value(){let e=this._object[this._key];return this._shallow&&(e=B(e)),this._value=e===void 0?this._defaultValue:e}set value(e){if(this._shallow&&kt(this._raw[this._key])){const n=this._object[this._key];if(kt(n)){n.value=e;return}}this._object[this._key]=e}get dep(){return yg(this._raw,this._key)}}function Wg(t,e,n){return new Hg(t,e,n)}class $g{constructor(e,n,i){this.fn=e,this.setter=n,this._value=void 0,this.dep=new _u(this),this.__v_isRef=!0,this.deps=void 0,this.depsTail=void 0,this.flags=16,this.globalVersion=io-1,this.next=void 0,this.effect=this,this.__v_isReadonly=!n,this.isSSR=i}notify(){if(this.flags|=16,!(this.flags&8)&&Dt!==this)return Bh(this,!0),!0}get value(){const e=this.dep.track();return zh(this),e&&(e.version=this.dep.version),this._value}set value(e){this.setter&&this.setter(e)}}function Xg(t,e,n=!1){let i,s;return st(t)?i=t:(i=t.get,s=t.set),new $g(i,s,n)}const Ro={},da=new WeakMap;let xs;function qg(t,e=!1,n=xs){if(n){let i=da.get(n);i||da.set(n,i=[]),i.push(t)}}function Yg(t,e,n=It){const{immediate:i,deep:s,once:r,scheduler:o,augmentJob:a,call:l}=n,c=b=>s?b:wn(b)||s===!1||s===0?Ei(b,1):Ei(b);let u,f,d,p,g=!1,M=!1;if(kt(t)?(f=()=>t.value,g=wn(t)):Ri(t)?(f=()=>c(t),g=!0):Qe(t)?(M=!0,g=t.some(b=>Ri(b)||wn(b)),f=()=>t.map(b=>{if(kt(b))return b.value;if(Ri(b))return c(b);if(st(b))return l?l(b,2):b()})):st(t)?e?f=l?()=>l(t,2):t:f=()=>{if(d){Di();try{d()}finally{Ni()}}const b=xs;xs=u;try{return l?l(t,3,[p]):t(p)}finally{xs=b}}:f=kn,e&&s){const b=f,L=s===!0?1/0:s;f=()=>Ei(b(),L)}const _=Uh(),m=()=>{u.stop(),_&&_.active&&fu(_.effects,u)};if(r&&e){const b=e;e=(...L)=>{b(...L),m()}}let v=M?new Array(t.length).fill(Ro):Ro;const w=b=>{if(!(!(u.flags&1)||!u.dirty&&!b))if(e){const L=u.run();if(s||g||(M?L.some((C,T)=>si(C,v[T])):si(L,v))){d&&d();const C=xs;xs=u;try{const T=[L,v===Ro?void 0:M&&v[0]===Ro?[]:v,p];v=L,l?l(e,3,T):e(...T)}finally{xs=C}}}else u.run()};return a&&a(w),u=new Fh(f),u.scheduler=o?()=>o(w,!1):w,p=b=>qg(b,!1,u),d=u.onStop=()=>{const b=da.get(u);if(b){if(l)l(b,4);else for(const L of b)L();da.delete(u)}},e?i?w(!0):v=u.run():o?o(w.bind(null,!0),!0):u.run(),m.pause=u.pause.bind(u),m.resume=u.resume.bind(u),m.stop=m,m}function Ei(t,e=1/0,n){if(e<=0||!Et(t)||t.__v_skip||(n=n||new Map,(n.get(t)||0)>=e))return t;if(n.set(t,e),e--,kt(t))Ei(t.value,e,n);else if(Qe(t))for(let i=0;i<t.length;i++)Ei(t[i],e,n);else if(yr(t)||or(t))t.forEach(i=>{Ei(i,e,n)});else if(Ch(t)){for(const i in t)Ei(t[i],e,n);for(const i of Object.getOwnPropertySymbols(t))Object.prototype.propertyIsEnumerable.call(t,i)&&Ei(t[i],e,n)}return t}/**
* @vue/runtime-core v3.5.33
* (c) 2018-present Yuxi (Evan) You and Vue contributors
* @license MIT
**/function So(t,e,n,i){try{return i?t(...i):t()}catch(s){Fa(s,e,n)}}function Hn(t,e,n,i){if(st(t)){const s=So(t,e,n,i);return s&&Ah(s)&&s.catch(r=>{Fa(r,e,n)}),s}if(Qe(t)){const s=[];for(let r=0;r<t.length;r++)s.push(Hn(t[r],e,n,i));return s}}function Fa(t,e,n,i=!0){const s=e?e.vnode:null,{errorHandler:r,throwUnhandledErrorInProduction:o}=e&&e.appContext.config||It;if(e){let a=e.parent;const l=e.proxy,c=`https://vuejs.org/error-reference/#runtime-${n}`;for(;a;){const u=a.ec;if(u){for(let f=0;f<u.length;f++)if(u[f](t,l,c)===!1)return}a=a.parent}if(r){Di(),So(r,null,10,[t,l,c]),Ni();return}}jg(t,n,s,i,o)}function jg(t,e,n,i=!0,s=!1){if(s)throw t;console.error(t)}const mn=[];let Qn=-1;const ar=[];let es=null,er=0;const Qh=Promise.resolve();let fa=null;function Ps(t){const e=fa||Qh;return t?e.then(this?t.bind(this):t):e}function Kg(t){let e=Qn+1,n=mn.length;for(;e<n;){const i=e+n>>>1,s=mn[i],r=ro(s);r<t||r===t&&s.flags&2?e=i+1:n=i}return e}function Mu(t){if(!(t.flags&1)){const e=ro(t),n=mn[mn.length-1];!n||!(t.flags&2)&&e>=ro(n)?mn.push(t):mn.splice(Kg(e),0,t),t.flags|=1,ep()}}function ep(){fa||(fa=Qh.then(np))}function Zg(t){Qe(t)?ar.push(...t):es&&t.id===-1?es.splice(er+1,0,t):t.flags&1||(ar.push(t),t.flags|=1),ep()}function fd(t,e,n=Qn+1){for(;n<mn.length;n++){const i=mn[n];if(i&&i.flags&2){if(t&&i.id!==t.uid)continue;mn.splice(n,1),n--,i.flags&4&&(i.flags&=-2),i(),i.flags&4||(i.flags&=-2)}}}function tp(t){if(ar.length){const e=[...new Set(ar)].sort((n,i)=>ro(n)-ro(i));if(ar.length=0,es){es.push(...e);return}for(es=e,er=0;er<es.length;er++){const n=es[er];n.flags&4&&(n.flags&=-2),n.flags&8||n(),n.flags&=-2}es=null,er=0}}const ro=t=>t.id==null?t.flags&2?-1:1/0:t.id;function np(t){const e=kn;try{for(Qn=0;Qn<mn.length;Qn++){const n=mn[Qn];n&&!(n.flags&8)&&(n.flags&4&&(n.flags&=-2),So(n,n.i,n.i?15:14),n.flags&4||(n.flags&=-2))}}finally{for(;Qn<mn.length;Qn++){const n=mn[Qn];n&&(n.flags&=-2)}Qn=-1,mn.length=0,tp(),fa=null,(mn.length||ar.length)&&np()}}let Qt=null,ip=null;function ha(t){const e=Qt;return Qt=t,ip=t&&t.type.__scopeId||null,e}function Ye(t,e=Qt,n){if(!e||t._n)return t;const i=(...s)=>{i._d&&ga(-1);const r=ha(e);let o;try{o=t(...s)}finally{ha(r),i._d&&ga(1)}return o};return i._n=!0,i._c=!0,i._d=!0,i}function bt(t,e){if(Qt===null)return t;const n=Ga(Qt),i=t.dirs||(t.dirs=[]);for(let s=0;s<e.length;s++){let[r,o,a,l=It]=e[s];r&&(st(r)&&(r={mounted:r,updated:r}),r.deep&&Ei(o),i.push({dir:r,instance:n,value:o,oldValue:void 0,arg:a,modifiers:l}))}return t}function fs(t,e,n,i){const s=t.dirs,r=e&&e.dirs;for(let o=0;o<s.length;o++){const a=s[o];r&&(a.oldValue=r[o].value);let l=a.dir[i];l&&(Di(),Hn(l,n,8,[t.el,a,t,e]),Ni())}}function ea(t,e){if(an){let n=an.provides;const i=an.parent&&an.parent.provides;i===n&&(n=an.provides=Object.create(i)),n[t]=e}}function ai(t,e,n=!1){const i=za();if(i||Rs){let s=Rs?Rs._context.provides:i?i.parent==null||i.ce?i.vnode.appContext&&i.vnode.appContext.provides:i.parent.provides:void 0;if(s&&t in s)return s[t];if(arguments.length>1)return n&&st(e)?e.call(i&&i.proxy):e}}function Jg(){return!!(za()||Rs)}const Qg=Symbol.for("v-scx"),e_=()=>ai(Qg);function zn(t,e,n){return sp(t,e,n)}function sp(t,e,n=It){const{immediate:i,deep:s,flush:r,once:o}=n,a=Vt({},n),l=e&&i||!e&&r!=="post";let c;if(co){if(r==="sync"){const p=e_();c=p.__watcherHandles||(p.__watcherHandles=[])}else if(!l){const p=()=>{};return p.stop=kn,p.resume=kn,p.pause=kn,p}}const u=an;a.call=(p,g,M)=>Hn(p,u,g,M);let f=!1;r==="post"?a.scheduler=p=>{hn(p,u&&u.suspense)}:r!=="sync"&&(f=!0,a.scheduler=(p,g)=>{g?p():Mu(p)}),a.augmentJob=p=>{e&&(p.flags|=4),f&&(p.flags|=2,u&&(p.id=u.uid,p.i=u))};const d=Yg(t,e,a);return co&&(c?c.push(d):l&&d()),d}function t_(t,e,n){const i=this.proxy,s=Ut(t)?t.includes(".")?rp(i,t):()=>i[t]:t.bind(i,i);let r;st(e)?r=e:(r=e.handler,n=e);const o=Mo(this),a=sp(s,r.bind(i),n);return o(),a}function rp(t,e){const n=e.split(".");return()=>{let i=t;for(let s=0;s<n.length&&i;s++)i=i[n[s]];return i}}const Zi=new WeakMap,op=Symbol("_vte"),ap=t=>t.__isTeleport,Ms=t=>t&&(t.disabled||t.disabled===""),n_=t=>t&&(t.defer||t.defer===""),hd=t=>typeof SVGElement<"u"&&t instanceof SVGElement,pd=t=>typeof MathMLElement=="function"&&t instanceof MathMLElement,nc=(t,e)=>{const n=t&&t.to;return Ut(n)?e?e(n):null:n},i_={name:"Teleport",__isTeleport:!0,process(t,e,n,i,s,r,o,a,l,c){const{mc:u,pc:f,pbc:d,o:{insert:p,querySelector:g,createText:M,createComment:_,parentNode:m}}=c,v=Ms(e.props);let{dynamicChildren:w}=e;const b=(T,x,E)=>{T.shapeFlag&16&&u(T.children,x,E,s,r,o,a,l)},L=(T=e)=>{const x=Ms(T.props),E=T.target=nc(T.props,g),V=ic(E,T,M,p);E&&(o!=="svg"&&hd(E)?o="svg":o!=="mathml"&&pd(E)&&(o="mathml"),s&&s.isCE&&(s.ce._teleportTargets||(s.ce._teleportTargets=new Set)).add(E),x||(b(T,E,V),kr(T,!1)))},C=T=>{const x=()=>{if(Zi.get(T)===x){if(Zi.delete(T),Ms(T.props)){const E=m(T.el)||n;b(T,E,T.anchor),kr(T,!0)}L(T)}};Zi.set(T,x),hn(x,r)};if(t==null){const T=e.el=M(""),x=e.anchor=M("");if(p(T,n,i),p(x,n,i),n_(e.props)||r&&r.pendingBranch){C(e);return}v&&(b(e,n,x),kr(e,!0)),L()}else{e.el=t.el;const T=e.anchor=t.anchor,x=Zi.get(t);if(x){x.flags|=8,Zi.delete(t),C(e);return}e.targetStart=t.targetStart;const E=e.target=t.target,V=e.targetAnchor=t.targetAnchor,D=Ms(t.props),F=D?n:E,Z=D?T:V;if(o==="svg"||hd(E)?o="svg":(o==="mathml"||pd(E))&&(o="mathml"),w?(d(t.dynamicChildren,w,F,s,r,o,a),wu(t,e,!0)):l||f(t,e,F,Z,s,r,o,a,!1),v)D?e.props&&t.props&&e.props.to!==t.props.to&&(e.props.to=t.props.to):Po(e,n,T,c,1);else if((e.props&&e.props.to)!==(t.props&&t.props.to)){const ee=e.target=nc(e.props,g);ee&&Po(e,ee,null,c,0)}else D&&Po(e,E,V,c,1);kr(e,v)}},remove(t,e,n,{um:i,o:{remove:s}},r){const{shapeFlag:o,children:a,anchor:l,targetStart:c,targetAnchor:u,target:f,props:d}=t;let p=r||!Ms(d);const g=Zi.get(t);if(g&&(g.flags|=8,Zi.delete(t),p=!1),f&&(s(c),s(u)),r&&s(l),o&16)for(let M=0;M<a.length;M++){const _=a[M];i(_,e,n,p,!!_.dynamicChildren)}},move:Po,hydrate:s_};function Po(t,e,n,{o:{insert:i},m:s},r=2){r===0&&i(t.targetAnchor,e,n);const{el:o,anchor:a,shapeFlag:l,children:c,props:u}=t,f=r===2;if(f&&i(o,e,n),!Zi.has(t)&&(!f||Ms(u))&&l&16)for(let d=0;d<c.length;d++)s(c[d],e,n,2);f&&i(a,e,n)}function s_(t,e,n,i,s,r,{o:{nextSibling:o,parentNode:a,querySelector:l,insert:c,createText:u}},f){function d(_,m){let v=m;for(;v;){if(v&&v.nodeType===8){if(v.data==="teleport start anchor")e.targetStart=v;else if(v.data==="teleport anchor"){e.targetAnchor=v,_._lpa=e.targetAnchor&&o(e.targetAnchor);break}}v=o(v)}}function p(_,m){m.anchor=f(o(_),m,a(_),n,i,s,r)}const g=e.target=nc(e.props,l),M=Ms(e.props);if(g){const _=g._lpa||g.firstChild;e.shapeFlag&16&&(M?(p(t,e),d(g,_),e.targetAnchor||ic(g,e,u,c,a(t)===g?t:null)):(e.anchor=o(t),d(g,_),e.targetAnchor||ic(g,e,u,c),f(_&&o(_),e,g,n,i,s,r))),kr(e,M)}else M&&e.shapeFlag&16&&(p(t,e),e.targetStart=t,e.targetAnchor=o(t));return e.anchor&&o(e.anchor)}const lp=i_;function kr(t,e){const n=t.ctx;if(n&&n.ut){let i,s;for(e?(i=t.el,s=t.anchor):(i=t.targetStart,s=t.targetAnchor);i&&i!==s;)i.nodeType===1&&i.setAttribute("data-v-owner",n.uid),i=i.nextSibling;n.ut()}}function ic(t,e,n,i,s=null){const r=e.targetStart=n(""),o=e.targetAnchor=n("");return r[op]=o,t&&(i(r,t,s),i(o,t,s)),o}const ei=Symbol("_leaveCb"),Rr=Symbol("_enterCb");function cp(){const t={isMounted:!1,isLeaving:!1,isUnmounting:!1,leavingVNodes:new Map};return us(()=>{t.isMounted=!0}),_p(()=>{t.isUnmounting=!0}),t}const Pn=[Function,Array],up={mode:String,appear:Boolean,persisted:Boolean,onBeforeEnter:Pn,onEnter:Pn,onAfterEnter:Pn,onEnterCancelled:Pn,onBeforeLeave:Pn,onLeave:Pn,onAfterLeave:Pn,onLeaveCancelled:Pn,onBeforeAppear:Pn,onAppear:Pn,onAfterAppear:Pn,onAppearCancelled:Pn},dp=t=>{const e=t.subTree;return e.component?dp(e.component):e},r_={name:"BaseTransition",props:up,setup(t,{slots:e}){const n=za(),i=cp();return()=>{const s=e.default&&yu(e.default(),!0),r=s&&s.length?fp(s):n.subTree?it():void 0;if(!r)return;const o=pt(t),{mode:a}=o;if(i.isLeaving)return sl(r);const l=md(r);if(!l)return sl(r);let c=oo(l,o,i,n,f=>c=f);l.type!==on&&Is(l,c);let u=n.subTree&&md(n.subTree);if(u&&u.type!==on&&!ys(u,l)&&dp(n).type!==on){let f=oo(u,o,i,n);if(Is(u,f),a==="out-in"&&l.type!==on)return i.isLeaving=!0,f.afterLeave=()=>{i.isLeaving=!1,n.job.flags&8||n.update(),delete f.afterLeave,u=void 0},sl(r);a==="in-out"&&l.type!==on?f.delayLeave=(d,p,g)=>{const M=hp(i,u);M[String(u.key)]=u,d[ei]=()=>{p(),d[ei]=void 0,delete c.delayedLeave,u=void 0},c.delayedLeave=()=>{g(),delete c.delayedLeave,u=void 0}}:u=void 0}else u&&(u=void 0);return r}}};function fp(t){let e=t[0];if(t.length>1){for(const n of t)if(n.type!==on){e=n;break}}return e}const o_=r_;function hp(t,e){const{leavingVNodes:n}=t;let i=n.get(e.type);return i||(i=Object.create(null),n.set(e.type,i)),i}function oo(t,e,n,i,s){const{appear:r,mode:o,persisted:a=!1,onBeforeEnter:l,onEnter:c,onAfterEnter:u,onEnterCancelled:f,onBeforeLeave:d,onLeave:p,onAfterLeave:g,onLeaveCancelled:M,onBeforeAppear:_,onAppear:m,onAfterAppear:v,onAppearCancelled:w}=e,b=String(t.key),L=hp(n,t),C=(E,V)=>{E&&Hn(E,i,9,V)},T=(E,V)=>{const D=V[1];C(E,V),Qe(E)?E.every(F=>F.length<=1)&&D():E.length<=1&&D()},x={mode:o,persisted:a,beforeEnter(E){let V=l;if(!n.isMounted)if(r)V=_||l;else return;E[ei]&&E[ei](!0);const D=L[b];D&&ys(t,D)&&D.el[ei]&&D.el[ei](),C(V,[E])},enter(E){if(L[b]===t)return;let V=c,D=u,F=f;if(!n.isMounted)if(r)V=m||c,D=v||u,F=w||f;else return;let Z=!1;E[Rr]=G=>{Z||(Z=!0,G?C(F,[E]):C(D,[E]),x.delayedLeave&&x.delayedLeave(),E[Rr]=void 0)};const ee=E[Rr].bind(null,!1);V?T(V,[E,ee]):ee()},leave(E,V){const D=String(t.key);if(E[Rr]&&E[Rr](!0),n.isUnmounting)return V();C(d,[E]);let F=!1;E[ei]=ee=>{F||(F=!0,V(),ee?C(M,[E]):C(g,[E]),E[ei]=void 0,L[D]===t&&delete L[D])};const Z=E[ei].bind(null,!1);L[D]=t,p?T(p,[E,Z]):Z()},clone(E){const V=oo(E,e,n,i,s);return s&&s(V),V}};return x}function sl(t){if(Oa(t))return t=os(t),t.children=null,t}function md(t){if(!Oa(t))return ap(t.type)&&t.children?fp(t.children):t;if(t.component)return t.component.subTree;const{shapeFlag:e,children:n}=t;if(n){if(e&16)return n[0];if(e&32&&st(n.default))return n.default()}}function Is(t,e){t.shapeFlag&6&&t.component?(t.transition=e,Is(t.component.subTree,e)):t.shapeFlag&128?(t.ssContent.transition=e.clone(t.ssContent),t.ssFallback.transition=e.clone(t.ssFallback)):t.transition=e}function yu(t,e=!1,n){let i=[],s=0;for(let r=0;r<t.length;r++){let o=t[r];const a=n==null?o.key:String(n)+String(o.key!=null?o.key:r);o.type===Ve?(o.patchFlag&128&&s++,i=i.concat(yu(o.children,e,a))):(e||o.type!==on)&&i.push(a!=null?os(o,{key:a}):o)}if(s>1)for(let r=0;r<i.length;r++)i[r].patchFlag=-2;return i}function Sn(t,e){return st(t)?(()=>Vt({name:t.name},e,{setup:t}))():t}function pp(t){t.ids=[t.ids[0]+t.ids[2]+++"-",0,0]}function gd(t,e){let n;return!!((n=Object.getOwnPropertyDescriptor(t,e))&&!n.configurable)}const pa=new WeakMap;function Yr(t,e,n,i,s=!1){if(Qe(t)){t.forEach((M,_)=>Yr(M,e&&(Qe(e)?e[_]:e),n,i,s));return}if(lr(i)&&!s){i.shapeFlag&512&&i.type.__asyncResolved&&i.component.subTree.component&&Yr(t,e,n,i.component.subTree);return}const r=i.shapeFlag&4?Ga(i.component):i.el,o=s?null:r,{i:a,r:l}=t,c=e&&e.r,u=a.refs===It?a.refs={}:a.refs,f=a.setupState,d=pt(f),p=f===It?Th:M=>gd(u,M)?!1:yt(d,M),g=(M,_)=>!(_&&gd(u,_));if(c!=null&&c!==l){if(_d(e),Ut(c))u[c]=null,p(c)&&(f[c]=null);else if(kt(c)){const M=e;g(c,M.k)&&(c.value=null),M.k&&(u[M.k]=null)}}if(st(l))So(l,a,12,[o,u]);else{const M=Ut(l),_=kt(l);if(M||_){const m=()=>{if(t.f){const v=M?p(l)?f[l]:u[l]:g()||!t.k?l.value:u[t.k];if(s)Qe(v)&&fu(v,r);else if(Qe(v))v.includes(r)||v.push(r);else if(M)u[l]=[r],p(l)&&(f[l]=u[l]);else{const w=[r];g(l,t.k)&&(l.value=w),t.k&&(u[t.k]=w)}}else M?(u[l]=o,p(l)&&(f[l]=o)):_&&(g(l,t.k)&&(l.value=o),t.k&&(u[t.k]=o))};if(o){const v=()=>{m(),pa.delete(t)};v.id=-1,pa.set(t,v),hn(v,n)}else _d(t),m()}}}function _d(t){const e=pa.get(t);e&&(e.flags|=8,pa.delete(t))}Da().requestIdleCallback;Da().cancelIdleCallback;const lr=t=>!!t.type.__asyncLoader,Oa=t=>t.type.__isKeepAlive;function a_(t,e){mp(t,"a",e)}function l_(t,e){mp(t,"da",e)}function mp(t,e,n=an){const i=t.__wdc||(t.__wdc=()=>{let s=n;for(;s;){if(s.isDeactivated)return;s=s.parent}return t()});if(Ba(e,i,n),n){let s=n.parent;for(;s&&s.parent;)Oa(s.parent.vnode)&&c_(i,e,n,s),s=s.parent}}function c_(t,e,n,i){const s=Ba(e,t,i,!0);Ns(()=>{fu(i[e],s)},n)}function Ba(t,e,n=an,i=!1){if(n){const s=n[t]||(n[t]=[]),r=e.__weh||(e.__weh=(...o)=>{Di();const a=Mo(n),l=Hn(e,n,t,o);return a(),Ni(),l});return i?s.unshift(r):s.push(r),r}}const Bi=t=>(e,n=an)=>{(!co||t==="sp")&&Ba(t,(...i)=>e(...i),n)},u_=Bi("bm"),us=Bi("m"),d_=Bi("bu"),gp=Bi("u"),_p=Bi("bum"),Ns=Bi("um"),f_=Bi("sp"),h_=Bi("rtg"),p_=Bi("rtc");function m_(t,e=an){Ba("ec",t,e)}const bu="components";function sc(t,e){return xp(bu,t,!0,e)||t}const vp=Symbol.for("v-ndc");function g_(t){return Ut(t)?xp(bu,t,!1)||t:t||vp}function xp(t,e,n=!0,i=!1){const s=Qt||an;if(s){const r=s.type;if(t===bu){const a=ev(r,!1);if(a&&(a===e||a===gn(e)||a===Ia(gn(e))))return r}const o=vd(s[t]||r[t],e)||vd(s.appContext[t],e);return!o&&i?r:o}}function vd(t,e){return t&&(t[e]||t[gn(e)]||t[Ia(gn(e))])}function At(t,e,n,i){let s;const r=n&&n[i],o=Qe(t);if(o||Ut(t)){const a=o&&Ri(t);let l=!1,c=!1;a&&(l=!wn(t),c=Ui(t),t=Na(t)),s=new Array(t.length);for(let u=0,f=t.length;u<f;u++)s[u]=e(l?c?hr(Gn(t[u])):Gn(t[u]):t[u],u,void 0,r&&r[u])}else if(typeof t=="number"){s=new Array(t);for(let a=0;a<t;a++)s[a]=e(a+1,a,void 0,r&&r[a])}else if(Et(t))if(t[Symbol.iterator])s=Array.from(t,(a,l)=>e(a,l,void 0,r&&r[l]));else{const a=Object.keys(t);s=new Array(a.length);for(let l=0,c=a.length;l<c;l++){const u=a[l];s[l]=e(t[u],u,l,r&&r[l])}}else s=[];return n&&(n[i]=s),s}function ir(t,e,n={},i,s){if(Qt.ce||Qt.parent&&lr(Qt.parent)&&Qt.parent.ce){const c=Object.keys(n).length>0;return e!=="default"&&(n.name=e),X(),Ai(Ve,null,[pe("slot",n,i&&i())],c?-2:64)}let r=t[e];r&&r._c&&(r._d=!1),X();const o=r&&Sp(r(n)),a=n.key||o&&o.key,l=Ai(Ve,{key:(a&&!Cn(a)?a:`_${e}`)+(!o&&i?"_fb":"")},o||(i?i():[]),o&&t._===1?64:-2);return!s&&l.scopeId&&(l.slotScopeIds=[l.scopeId+"-s"]),r&&r._c&&(r._d=!0),l}function Sp(t){return t.some(e=>lo(e)?!(e.type===on||e.type===Ve&&!Sp(e.children)):!0)?t:null}const rc=t=>t?Bp(t)?Ga(t):rc(t.parent):null,jr=Vt(Object.create(null),{$:t=>t,$el:t=>t.vnode.el,$data:t=>t.data,$props:t=>t.props,$attrs:t=>t.attrs,$slots:t=>t.slots,$refs:t=>t.refs,$parent:t=>rc(t.parent),$root:t=>rc(t.root),$host:t=>t.ce,$emit:t=>t.emit,$options:t=>Eu(t),$forceUpdate:t=>t.f||(t.f=()=>{Mu(t.update)}),$nextTick:t=>t.n||(t.n=Ps.bind(t.proxy)),$watch:t=>t_.bind(t)}),rl=(t,e)=>t!==It&&!t.__isScriptSetup&&yt(t,e),__={get({_:t},e){if(e==="__v_skip")return!0;const{ctx:n,setupState:i,data:s,props:r,accessCache:o,type:a,appContext:l}=t;if(e[0]!=="$"){const d=o[e];if(d!==void 0)switch(d){case 1:return i[e];case 2:return s[e];case 4:return n[e];case 3:return r[e]}else{if(rl(i,e))return o[e]=1,i[e];if(s!==It&&yt(s,e))return o[e]=2,s[e];if(yt(r,e))return o[e]=3,r[e];if(n!==It&&yt(n,e))return o[e]=4,n[e];oc&&(o[e]=0)}}const c=jr[e];let u,f;if(c)return e==="$attrs"&&rn(t.attrs,"get",""),c(t);if((u=a.__cssModules)&&(u=u[e]))return u;if(n!==It&&yt(n,e))return o[e]=4,n[e];if(f=l.config.globalProperties,yt(f,e))return f[e]},set({_:t},e,n){const{data:i,setupState:s,ctx:r}=t;return rl(s,e)?(s[e]=n,!0):i!==It&&yt(i,e)?(i[e]=n,!0):yt(t.props,e)||e[0]==="$"&&e.slice(1)in t?!1:(r[e]=n,!0)},has({_:{data:t,setupState:e,accessCache:n,ctx:i,appContext:s,props:r,type:o}},a){let l;return!!(n[a]||t!==It&&a[0]!=="$"&&yt(t,a)||rl(e,a)||yt(r,a)||yt(i,a)||yt(jr,a)||yt(s.config.globalProperties,a)||(l=o.__cssModules)&&l[a])},defineProperty(t,e,n){return n.get!=null?t._.accessCache[e]=0:yt(n,"value")&&this.set(t,e,n.value,null),Reflect.defineProperty(t,e,n)}};function xd(t){return Qe(t)?t.reduce((e,n)=>(e[n]=null,e),{}):t}let oc=!0;function v_(t){const e=Eu(t),n=t.proxy,i=t.ctx;oc=!1,e.beforeCreate&&Sd(e.beforeCreate,t,"bc");const{data:s,computed:r,methods:o,watch:a,provide:l,inject:c,created:u,beforeMount:f,mounted:d,beforeUpdate:p,updated:g,activated:M,deactivated:_,beforeDestroy:m,beforeUnmount:v,destroyed:w,unmounted:b,render:L,renderTracked:C,renderTriggered:T,errorCaptured:x,serverPrefetch:E,expose:V,inheritAttrs:D,components:F,directives:Z,filters:ee}=e;if(c&&x_(c,i,null),o)for(const k in o){const I=o[k];st(I)&&(i[k]=I.bind(n))}if(s){const k=s.call(n,n);Et(k)&&(t.data=xo(k))}if(oc=!0,r)for(const k in r){const I=r[k],R=st(I)?I.bind(n,n):st(I.get)?I.get.bind(n,n):kn,re=!st(I)&&st(I.set)?I.set.bind(n):kn,Me=Xe({get:R,set:re});Object.defineProperty(i,k,{enumerable:!0,configurable:!0,get:()=>Me.value,set:he=>Me.value=he})}if(a)for(const k in a)Mp(a[k],i,n,k);if(l){const k=st(l)?l.call(n):l;Reflect.ownKeys(k).forEach(I=>{ea(I,k[I])})}u&&Sd(u,t,"c");function q(k,I){Qe(I)?I.forEach(R=>k(R.bind(n))):I&&k(I.bind(n))}if(q(u_,f),q(us,d),q(d_,p),q(gp,g),q(a_,M),q(l_,_),q(m_,x),q(p_,C),q(h_,T),q(_p,v),q(Ns,b),q(f_,E),Qe(V))if(V.length){const k=t.exposed||(t.exposed={});V.forEach(I=>{Object.defineProperty(k,I,{get:()=>n[I],set:R=>n[I]=R,enumerable:!0})})}else t.exposed||(t.exposed={});L&&t.render===kn&&(t.render=L),D!=null&&(t.inheritAttrs=D),F&&(t.components=F),Z&&(t.directives=Z),E&&pp(t)}function x_(t,e,n=kn){Qe(t)&&(t=ac(t));for(const i in t){const s=t[i];let r;Et(s)?"default"in s?r=ai(s.from||i,s.default,!0):r=ai(s.from||i):r=ai(s),kt(r)?Object.defineProperty(e,i,{enumerable:!0,configurable:!0,get:()=>r.value,set:o=>r.value=o}):e[i]=r}}function Sd(t,e,n){Hn(Qe(t)?t.map(i=>i.bind(e.proxy)):t.bind(e.proxy),e,n)}function Mp(t,e,n,i){let s=i.includes(".")?rp(n,i):()=>n[i];if(Ut(t)){const r=e[t];st(r)&&zn(s,r)}else if(st(t))zn(s,t.bind(n));else if(Et(t))if(Qe(t))t.forEach(r=>Mp(r,e,n,i));else{const r=st(t.handler)?t.handler.bind(n):e[t.handler];st(r)&&zn(s,r,t)}}function Eu(t){const e=t.type,{mixins:n,extends:i}=e,{mixins:s,optionsCache:r,config:{optionMergeStrategies:o}}=t.appContext,a=r.get(e);let l;return a?l=a:!s.length&&!n&&!i?l=e:(l={},s.length&&s.forEach(c=>ma(l,c,o,!0)),ma(l,e,o)),Et(e)&&r.set(e,l),l}function ma(t,e,n,i=!1){const{mixins:s,extends:r}=e;r&&ma(t,r,n,!0),s&&s.forEach(o=>ma(t,o,n,!0));for(const o in e)if(!(i&&o==="expose")){const a=S_[o]||n&&n[o];t[o]=a?a(t[o],e[o]):e[o]}return t}const S_={data:Md,props:yd,emits:yd,methods:Vr,computed:Vr,beforeCreate:un,created:un,beforeMount:un,mounted:un,beforeUpdate:un,updated:un,beforeDestroy:un,beforeUnmount:un,destroyed:un,unmounted:un,activated:un,deactivated:un,errorCaptured:un,serverPrefetch:un,components:Vr,directives:Vr,watch:y_,provide:Md,inject:M_};function Md(t,e){return e?t?function(){return Vt(st(t)?t.call(this,this):t,st(e)?e.call(this,this):e)}:e:t}function M_(t,e){return Vr(ac(t),ac(e))}function ac(t){if(Qe(t)){const e={};for(let n=0;n<t.length;n++)e[t[n]]=t[n];return e}return t}function un(t,e){return t?[...new Set([].concat(t,e))]:e}function Vr(t,e){return t?Vt(Object.create(null),t,e):e}function yd(t,e){return t?Qe(t)&&Qe(e)?[...new Set([...t,...e])]:Vt(Object.create(null),xd(t),xd(e??{})):e}function y_(t,e){if(!t)return e;if(!e)return t;const n=Vt(Object.create(null),t);for(const i in e)n[i]=un(t[i],e[i]);return n}function yp(){return{app:null,config:{isNativeTag:Th,performance:!1,globalProperties:{},optionMergeStrategies:{},errorHandler:void 0,warnHandler:void 0,compilerOptions:{}},mixins:[],components:{},directives:{},provides:Object.create(null),optionsCache:new WeakMap,propsCache:new WeakMap,emitsCache:new WeakMap}}let b_=0;function E_(t,e){return function(i,s=null){st(i)||(i=Vt({},i)),s!=null&&!Et(s)&&(s=null);const r=yp(),o=new WeakSet,a=[];let l=!1;const c=r.app={_uid:b_++,_component:i,_props:s,_container:null,_context:r,_instance:null,version:nv,get config(){return r.config},set config(u){},use(u,...f){return o.has(u)||(u&&st(u.install)?(o.add(u),u.install(c,...f)):st(u)&&(o.add(u),u(c,...f))),c},mixin(u){return r.mixins.includes(u)||r.mixins.push(u),c},component(u,f){return f?(r.components[u]=f,c):r.components[u]},directive(u,f){return f?(r.directives[u]=f,c):r.directives[u]},mount(u,f,d){if(!l){const p=c._ceVNode||pe(i,s);return p.appContext=r,d===!0?d="svg":d===!1&&(d=void 0),f&&e?e(p,u):t(p,u,d),l=!0,c._container=u,u.__vue_app__=c,Ga(p.component)}},onUnmount(u){a.push(u)},unmount(){l&&(Hn(a,c._instance,16),t(null,c._container),delete c._container.__vue_app__)},provide(u,f){return r.provides[u]=f,c},runWithContext(u){const f=Rs;Rs=c;try{return u()}finally{Rs=f}}};return c}}let Rs=null;const T_=(t,e)=>e==="modelValue"||e==="model-value"?t.modelModifiers:t[`${e}Modifiers`]||t[`${gn(e)}Modifiers`]||t[`${cs(e)}Modifiers`];function A_(t,e,...n){if(t.isUnmounted)return;const i=t.vnode.props||It;let s=n;const r=e.startsWith("update:"),o=r&&T_(i,e.slice(7));o&&(o.trim&&(s=n.map(u=>Ut(u)?u.trim():u)),o.number&&(s=n.map(La)));let a,l=i[a=Qa(e)]||i[a=Qa(gn(e))];!l&&r&&(l=i[a=Qa(cs(e))]),l&&Hn(l,t,6,s);const c=i[a+"Once"];if(c){if(!t.emitted)t.emitted={};else if(t.emitted[a])return;t.emitted[a]=!0,Hn(c,t,6,s)}}const w_=new WeakMap;function bp(t,e,n=!1){const i=n?w_:e.emitsCache,s=i.get(t);if(s!==void 0)return s;const r=t.emits;let o={},a=!1;if(!st(t)){const l=c=>{const u=bp(c,e,!0);u&&(a=!0,Vt(o,u))};!n&&e.mixins.length&&e.mixins.forEach(l),t.extends&&l(t.extends),t.mixins&&t.mixins.forEach(l)}return!r&&!a?(Et(t)&&i.set(t,null),null):(Qe(r)?r.forEach(l=>o[l]=null):Vt(o,r),Et(t)&&i.set(t,o),o)}function ka(t,e){return!t||!wa(e)?!1:(e=e.slice(2).replace(/Once$/,""),yt(t,e[0].toLowerCase()+e.slice(1))||yt(t,cs(e))||yt(t,e))}function ol(t){const{type:e,vnode:n,proxy:i,withProxy:s,propsOptions:[r],slots:o,attrs:a,emit:l,render:c,renderCache:u,props:f,data:d,setupState:p,ctx:g,inheritAttrs:M}=t,_=ha(t);let m,v;try{if(n.shapeFlag&4){const b=s||i,L=b;m=ni(c.call(L,b,u,f,p,d,g)),v=a}else{const b=e;m=ni(b.length>1?b(f,{attrs:a,slots:o,emit:l}):b(f,null)),v=e.props?a:C_(a)}}catch(b){Kr.length=0,Fa(b,t,1),m=pe(on)}let w=m;if(v&&M!==!1){const b=Object.keys(v),{shapeFlag:L}=w;b.length&&L&7&&(r&&b.some(Ca)&&(v=R_(v,r)),w=os(w,v,!1,!0))}return n.dirs&&(w=os(w,null,!1,!0),w.dirs=w.dirs?w.dirs.concat(n.dirs):n.dirs),n.transition&&Is(w,n.transition),m=w,ha(_),m}const C_=t=>{let e;for(const n in t)(n==="class"||n==="style"||wa(n))&&((e||(e={}))[n]=t[n]);return e},R_=(t,e)=>{const n={};for(const i in t)(!Ca(i)||!(i.slice(9)in e))&&(n[i]=t[i]);return n};function P_(t,e,n){const{props:i,children:s,component:r}=t,{props:o,children:a,patchFlag:l}=e,c=r.emitsOptions;if(e.dirs||e.transition)return!0;if(n&&l>=0){if(l&1024)return!0;if(l&16)return i?bd(i,o,c):!!o;if(l&8){const u=e.dynamicProps;for(let f=0;f<u.length;f++){const d=u[f];if(Ep(o,i,d)&&!ka(c,d))return!0}}}else return(s||a)&&(!a||!a.$stable)?!0:i===o?!1:i?o?bd(i,o,c):!0:!!o;return!1}function bd(t,e,n){const i=Object.keys(e);if(i.length!==Object.keys(t).length)return!0;for(let s=0;s<i.length;s++){const r=i[s];if(Ep(e,t,r)&&!ka(n,r))return!0}return!1}function Ep(t,e,n){const i=t[n],s=e[n];return n==="style"&&Et(i)&&Et(s)?!br(i,s):i!==s}function I_({vnode:t,parent:e,suspense:n},i){for(;e;){const s=e.subTree;if(s.suspense&&s.suspense.activeBranch===t&&(s.suspense.vnode.el=s.el=i,t=s),s===t)(t=e.vnode).el=i,e=e.parent;else break}n&&n.activeBranch===t&&(n.vnode.el=i)}const Tp={},Ap=()=>Object.create(Tp),wp=t=>Object.getPrototypeOf(t)===Tp;function L_(t,e,n,i=!1){const s={},r=Ap();t.propsDefaults=Object.create(null),Cp(t,e,s,r);for(const o in t.propsOptions[0])o in s||(s[o]=void 0);n?t.props=i?s:Kh(s):t.type.props?t.props=s:t.props=r,t.attrs=r}function D_(t,e,n,i){const{props:s,attrs:r,vnode:{patchFlag:o}}=t,a=pt(s),[l]=t.propsOptions;let c=!1;if((i||o>0)&&!(o&16)){if(o&8){const u=t.vnode.dynamicProps;for(let f=0;f<u.length;f++){let d=u[f];if(ka(t.emitsOptions,d))continue;const p=e[d];if(l)if(yt(r,d))p!==r[d]&&(r[d]=p,c=!0);else{const g=gn(d);s[g]=lc(l,a,g,p,t,!1)}else p!==r[d]&&(r[d]=p,c=!0)}}}else{Cp(t,e,s,r)&&(c=!0);let u;for(const f in a)(!e||!yt(e,f)&&((u=cs(f))===f||!yt(e,u)))&&(l?n&&(n[f]!==void 0||n[u]!==void 0)&&(s[f]=lc(l,a,f,void 0,t,!0)):delete s[f]);if(r!==a)for(const f in r)(!e||!yt(e,f))&&(delete r[f],c=!0)}c&&bi(t.attrs,"set","")}function Cp(t,e,n,i){const[s,r]=t.propsOptions;let o=!1,a;if(e)for(let l in e){if($r(l))continue;const c=e[l];let u;s&&yt(s,u=gn(l))?!r||!r.includes(u)?n[u]=c:(a||(a={}))[u]=c:ka(t.emitsOptions,l)||(!(l in i)||c!==i[l])&&(i[l]=c,o=!0)}if(r){const l=pt(n),c=a||It;for(let u=0;u<r.length;u++){const f=r[u];n[f]=lc(s,l,f,c[f],t,!yt(c,f))}}return o}function lc(t,e,n,i,s,r){const o=t[n];if(o!=null){const a=yt(o,"default");if(a&&i===void 0){const l=o.default;if(o.type!==Function&&!o.skipFactory&&st(l)){const{propsDefaults:c}=s;if(n in c)i=c[n];else{const u=Mo(s);i=c[n]=l.call(null,e),u()}}else i=l;s.ce&&s.ce._setProp(n,i)}o[0]&&(r&&!a?i=!1:o[1]&&(i===""||i===cs(n))&&(i=!0))}return i}const N_=new WeakMap;function Rp(t,e,n=!1){const i=n?N_:e.propsCache,s=i.get(t);if(s)return s;const r=t.props,o={},a=[];let l=!1;if(!st(t)){const u=f=>{l=!0;const[d,p]=Rp(f,e,!0);Vt(o,d),p&&a.push(...p)};!n&&e.mixins.length&&e.mixins.forEach(u),t.extends&&u(t.extends),t.mixins&&t.mixins.forEach(u)}if(!r&&!l)return Et(t)&&i.set(t,rr),rr;if(Qe(r))for(let u=0;u<r.length;u++){const f=gn(r[u]);Ed(f)&&(o[f]=It)}else if(r)for(const u in r){const f=gn(u);if(Ed(f)){const d=r[u],p=o[f]=Qe(d)||st(d)?{type:d}:Vt({},d),g=p.type;let M=!1,_=!0;if(Qe(g))for(let m=0;m<g.length;++m){const v=g[m],w=st(v)&&v.name;if(w==="Boolean"){M=!0;break}else w==="String"&&(_=!1)}else M=st(g)&&g.name==="Boolean";p[0]=M,p[1]=_,(M||yt(p,"default"))&&a.push(f)}}const c=[o,a];return Et(t)&&i.set(t,c),c}function Ed(t){return t[0]!=="$"&&!$r(t)}const Tu=t=>t==="_"||t==="_ctx"||t==="$stable",Au=t=>Qe(t)?t.map(ni):[ni(t)],U_=(t,e,n)=>{if(e._n)return e;const i=Ye((...s)=>Au(e(...s)),n);return i._c=!1,i},Pp=(t,e,n)=>{const i=t._ctx;for(const s in t){if(Tu(s))continue;const r=t[s];if(st(r))e[s]=U_(s,r,i);else if(r!=null){const o=Au(r);e[s]=()=>o}}},Ip=(t,e)=>{const n=Au(e);t.slots.default=()=>n},Lp=(t,e,n)=>{for(const i in e)(n||!Tu(i))&&(t[i]=e[i])},F_=(t,e,n)=>{const i=t.slots=Ap();if(t.vnode.shapeFlag&32){const s=e._;s?(Lp(i,e,n),n&&Rh(i,"_",s,!0)):Pp(e,i)}else e&&Ip(t,e)},O_=(t,e,n)=>{const{vnode:i,slots:s}=t;let r=!0,o=It;if(i.shapeFlag&32){const a=e._;a?n&&a===1?r=!1:Lp(s,e,n):(r=!e.$stable,Pp(e,s)),o=e}else e&&(Ip(t,e),o={default:1});if(r)for(const a in s)!Tu(a)&&o[a]==null&&delete s[a]},hn=G_;function B_(t){return k_(t)}function k_(t,e){const n=Da();n.__VUE__=!0;const{insert:i,remove:s,patchProp:r,createElement:o,createText:a,createComment:l,setText:c,setElementText:u,parentNode:f,nextSibling:d,setScopeId:p=kn,insertStaticContent:g}=t,M=(P,O,J,ue=null,fe=null,me=null,Ae=void 0,U=null,j=!!O.dynamicChildren)=>{if(P===O)return;P&&!ys(P,O)&&(ue=N(P),he(P,fe,me,!0),P=null),O.patchFlag===-2&&(j=!1,O.dynamicChildren=null);const{type:ie,ref:Ce,shapeFlag:oe}=O;switch(ie){case Va:_(P,O,J,ue);break;case on:m(P,O,J,ue);break;case ta:P==null&&v(O,J,ue,Ae);break;case Ve:F(P,O,J,ue,fe,me,Ae,U,j);break;default:oe&1?L(P,O,J,ue,fe,me,Ae,U,j):oe&6?Z(P,O,J,ue,fe,me,Ae,U,j):(oe&64||oe&128)&&ie.process(P,O,J,ue,fe,me,Ae,U,j,xe)}Ce!=null&&fe?Yr(Ce,P&&P.ref,me,O||P,!O):Ce==null&&P&&P.ref!=null&&Yr(P.ref,null,me,P,!0)},_=(P,O,J,ue)=>{if(P==null)i(O.el=a(O.children),J,ue);else{const fe=O.el=P.el;O.children!==P.children&&c(fe,O.children)}},m=(P,O,J,ue)=>{P==null?i(O.el=l(O.children||""),J,ue):O.el=P.el},v=(P,O,J,ue)=>{[P.el,P.anchor]=g(P.children,O,J,ue,P.el,P.anchor)},w=({el:P,anchor:O},J,ue)=>{let fe;for(;P&&P!==O;)fe=d(P),i(P,J,ue),P=fe;i(O,J,ue)},b=({el:P,anchor:O})=>{let J;for(;P&&P!==O;)J=d(P),s(P),P=J;s(O)},L=(P,O,J,ue,fe,me,Ae,U,j)=>{if(O.type==="svg"?Ae="svg":O.type==="math"&&(Ae="mathml"),P==null)C(O,J,ue,fe,me,Ae,U,j);else{const ie=P.el&&P.el._isVueCE?P.el:null;try{ie&&ie._beginPatch(),E(P,O,fe,me,Ae,U,j)}finally{ie&&ie._endPatch()}}},C=(P,O,J,ue,fe,me,Ae,U)=>{let j,ie;const{props:Ce,shapeFlag:oe,transition:De,dirs:A}=P;if(j=P.el=o(P.type,me,Ce&&Ce.is,Ce),oe&8?u(j,P.children):oe&16&&x(P.children,j,null,ue,fe,al(P,me),Ae,U),A&&fs(P,null,ue,"created"),T(j,P,P.scopeId,Ae,ue),Ce){for(const $ in Ce)$!=="value"&&!$r($)&&r(j,$,null,Ce[$],me,ue);"value"in Ce&&r(j,"value",null,Ce.value,me),(ie=Ce.onVnodeBeforeMount)&&Yn(ie,ue,P)}A&&fs(P,null,ue,"beforeMount");const S=V_(fe,De);S&&De.beforeEnter(j),i(j,O,J),((ie=Ce&&Ce.onVnodeMounted)||S||A)&&hn(()=>{try{ie&&Yn(ie,ue,P),S&&De.enter(j),A&&fs(P,null,ue,"mounted")}finally{}},fe)},T=(P,O,J,ue,fe)=>{if(J&&p(P,J),ue)for(let me=0;me<ue.length;me++)p(P,ue[me]);if(fe){let me=fe.subTree;if(O===me||Up(me.type)&&(me.ssContent===O||me.ssFallback===O)){const Ae=fe.vnode;T(P,Ae,Ae.scopeId,Ae.slotScopeIds,fe.parent)}}},x=(P,O,J,ue,fe,me,Ae,U,j=0)=>{for(let ie=j;ie<P.length;ie++){const Ce=P[ie]=U?yi(P[ie]):ni(P[ie]);M(null,Ce,O,J,ue,fe,me,Ae,U)}},E=(P,O,J,ue,fe,me,Ae)=>{const U=O.el=P.el;let{patchFlag:j,dynamicChildren:ie,dirs:Ce}=O;j|=P.patchFlag&16;const oe=P.props||It,De=O.props||It;let A;if(J&&hs(J,!1),(A=De.onVnodeBeforeUpdate)&&Yn(A,J,O,P),Ce&&fs(O,P,J,"beforeUpdate"),J&&hs(J,!0),(oe.innerHTML&&De.innerHTML==null||oe.textContent&&De.textContent==null)&&u(U,""),ie?V(P.dynamicChildren,ie,U,J,ue,al(O,fe),me):Ae||I(P,O,U,null,J,ue,al(O,fe),me,!1),j>0){if(j&16)D(U,oe,De,J,fe);else if(j&2&&oe.class!==De.class&&r(U,"class",null,De.class,fe),j&4&&r(U,"style",oe.style,De.style,fe),j&8){const S=O.dynamicProps;for(let $=0;$<S.length;$++){const ce=S[$],ge=oe[ce],Se=De[ce];(Se!==ge||ce==="value")&&r(U,ce,ge,Se,fe,J)}}j&1&&P.children!==O.children&&u(U,O.children)}else!Ae&&ie==null&&D(U,oe,De,J,fe);((A=De.onVnodeUpdated)||Ce)&&hn(()=>{A&&Yn(A,J,O,P),Ce&&fs(O,P,J,"updated")},ue)},V=(P,O,J,ue,fe,me,Ae)=>{for(let U=0;U<O.length;U++){const j=P[U],ie=O[U],Ce=j.el&&(j.type===Ve||!ys(j,ie)||j.shapeFlag&198)?f(j.el):J;M(j,ie,Ce,null,ue,fe,me,Ae,!0)}},D=(P,O,J,ue,fe)=>{if(O!==J){if(O!==It)for(const me in O)!$r(me)&&!(me in J)&&r(P,me,O[me],null,fe,ue);for(const me in J){if($r(me))continue;const Ae=J[me],U=O[me];Ae!==U&&me!=="value"&&r(P,me,U,Ae,fe,ue)}"value"in J&&r(P,"value",O.value,J.value,fe)}},F=(P,O,J,ue,fe,me,Ae,U,j)=>{const ie=O.el=P?P.el:a(""),Ce=O.anchor=P?P.anchor:a("");let{patchFlag:oe,dynamicChildren:De,slotScopeIds:A}=O;A&&(U=U?U.concat(A):A),P==null?(i(ie,J,ue),i(Ce,J,ue),x(O.children||[],J,Ce,fe,me,Ae,U,j)):oe>0&&oe&64&&De&&P.dynamicChildren&&P.dynamicChildren.length===De.length?(V(P.dynamicChildren,De,J,fe,me,Ae,U),(O.key!=null||fe&&O===fe.subTree)&&wu(P,O,!0)):I(P,O,J,Ce,fe,me,Ae,U,j)},Z=(P,O,J,ue,fe,me,Ae,U,j)=>{O.slotScopeIds=U,P==null?O.shapeFlag&512?fe.ctx.activate(O,J,ue,Ae,j):ee(O,J,ue,fe,me,Ae,j):G(P,O,j)},ee=(P,O,J,ue,fe,me,Ae)=>{const U=P.component=j_(P,ue,fe);if(Oa(P)&&(U.ctx.renderer=xe),K_(U,!1,Ae),U.asyncDep){if(fe&&fe.registerDep(U,q,Ae),!P.el){const j=U.subTree=pe(on);m(null,j,O,J),P.placeholder=j.el}}else q(U,P,O,J,fe,me,Ae)},G=(P,O,J)=>{const ue=O.component=P.component;if(P_(P,O,J))if(ue.asyncDep&&!ue.asyncResolved){k(ue,O,J);return}else ue.next=O,ue.update();else O.el=P.el,ue.vnode=O},q=(P,O,J,ue,fe,me,Ae)=>{const U=()=>{if(P.isMounted){let{next:oe,bu:De,u:A,parent:S,vnode:$}=P;{const de=Dp(P);if(de){oe&&(oe.el=$.el,k(P,oe,Ae)),de.asyncDep.then(()=>{hn(()=>{P.isUnmounted||ie()},fe)});return}}let ce=oe,ge;hs(P,!1),oe?(oe.el=$.el,k(P,oe,Ae)):oe=$,De&&Qo(De),(ge=oe.props&&oe.props.onVnodeBeforeUpdate)&&Yn(ge,S,oe,$),hs(P,!0);const Se=ol(P),Ee=P.subTree;P.subTree=Se,M(Ee,Se,f(Ee.el),N(Ee),P,fe,me),oe.el=Se.el,ce===null&&I_(P,Se.el),A&&hn(A,fe),(ge=oe.props&&oe.props.onVnodeUpdated)&&hn(()=>Yn(ge,S,oe,$),fe)}else{let oe;const{el:De,props:A}=O,{bm:S,m:$,parent:ce,root:ge,type:Se}=P,Ee=lr(O);if(hs(P,!1),S&&Qo(S),!Ee&&(oe=A&&A.onVnodeBeforeMount)&&Yn(oe,ce,O),hs(P,!0),De&&Je){const de=()=>{P.subTree=ol(P),Je(De,P.subTree,P,fe,null)};Ee&&Se.__asyncHydrate?Se.__asyncHydrate(De,P,de):de()}else{ge.ce&&ge.ce._hasShadowRoot()&&ge.ce._injectChildStyle(Se,P.parent?P.parent.type:void 0);const de=P.subTree=ol(P);M(null,de,J,ue,P,fe,me),O.el=de.el}if($&&hn($,fe),!Ee&&(oe=A&&A.onVnodeMounted)){const de=O;hn(()=>Yn(oe,ce,de),fe)}(O.shapeFlag&256||ce&&lr(ce.vnode)&&ce.vnode.shapeFlag&256)&&P.a&&hn(P.a,fe),P.isMounted=!0,O=J=ue=null}};P.scope.on();const j=P.effect=new Fh(U);P.scope.off();const ie=P.update=j.run.bind(j),Ce=P.job=j.runIfDirty.bind(j);Ce.i=P,Ce.id=P.uid,j.scheduler=()=>Mu(Ce),hs(P,!0),ie()},k=(P,O,J)=>{O.component=P;const ue=P.vnode.props;P.vnode=O,P.next=null,D_(P,O.props,ue,J),O_(P,O.children,J),Di(),fd(P),Ni()},I=(P,O,J,ue,fe,me,Ae,U,j=!1)=>{const ie=P&&P.children,Ce=P?P.shapeFlag:0,oe=O.children,{patchFlag:De,shapeFlag:A}=O;if(De>0){if(De&128){re(ie,oe,J,ue,fe,me,Ae,U,j);return}else if(De&256){R(ie,oe,J,ue,fe,me,Ae,U,j);return}}A&8?(Ce&16&&H(ie,fe,me),oe!==ie&&u(J,oe)):Ce&16?A&16?re(ie,oe,J,ue,fe,me,Ae,U,j):H(ie,fe,me,!0):(Ce&8&&u(J,""),A&16&&x(oe,J,ue,fe,me,Ae,U,j))},R=(P,O,J,ue,fe,me,Ae,U,j)=>{P=P||rr,O=O||rr;const ie=P.length,Ce=O.length,oe=Math.min(ie,Ce);let De;for(De=0;De<oe;De++){const A=O[De]=j?yi(O[De]):ni(O[De]);M(P[De],A,J,null,fe,me,Ae,U,j)}ie>Ce?H(P,fe,me,!0,!1,oe):x(O,J,ue,fe,me,Ae,U,j,oe)},re=(P,O,J,ue,fe,me,Ae,U,j)=>{let ie=0;const Ce=O.length;let oe=P.length-1,De=Ce-1;for(;ie<=oe&&ie<=De;){const A=P[ie],S=O[ie]=j?yi(O[ie]):ni(O[ie]);if(ys(A,S))M(A,S,J,null,fe,me,Ae,U,j);else break;ie++}for(;ie<=oe&&ie<=De;){const A=P[oe],S=O[De]=j?yi(O[De]):ni(O[De]);if(ys(A,S))M(A,S,J,null,fe,me,Ae,U,j);else break;oe--,De--}if(ie>oe){if(ie<=De){const A=De+1,S=A<Ce?O[A].el:ue;for(;ie<=De;)M(null,O[ie]=j?yi(O[ie]):ni(O[ie]),J,S,fe,me,Ae,U,j),ie++}}else if(ie>De)for(;ie<=oe;)he(P[ie],fe,me,!0),ie++;else{const A=ie,S=ie,$=new Map;for(ie=S;ie<=De;ie++){const Le=O[ie]=j?yi(O[ie]):ni(O[ie]);Le.key!=null&&$.set(Le.key,ie)}let ce,ge=0;const Se=De-S+1;let Ee=!1,de=0;const _e=new Array(Se);for(ie=0;ie<Se;ie++)_e[ie]=0;for(ie=A;ie<=oe;ie++){const Le=P[ie];if(ge>=Se){he(Le,fe,me,!0);continue}let Te;if(Le.key!=null)Te=$.get(Le.key);else for(ce=S;ce<=De;ce++)if(_e[ce-S]===0&&ys(Le,O[ce])){Te=ce;break}Te===void 0?he(Le,fe,me,!0):(_e[Te-S]=ie+1,Te>=de?de=Te:Ee=!0,M(Le,O[Te],J,null,fe,me,Ae,U,j),ge++)}const Ne=Ee?z_(_e):rr;for(ce=Ne.length-1,ie=Se-1;ie>=0;ie--){const Le=S+ie,Te=O[Le],we=O[Le+1],nt=Le+1<Ce?we.el||Np(we):ue;_e[ie]===0?M(null,Te,J,nt,fe,me,Ae,U,j):Ee&&(ce<0||ie!==Ne[ce]?Me(Te,J,nt,2):ce--)}}},Me=(P,O,J,ue,fe=null)=>{const{el:me,type:Ae,transition:U,children:j,shapeFlag:ie}=P;if(ie&6){Me(P.component.subTree,O,J,ue);return}if(ie&128){P.suspense.move(O,J,ue);return}if(ie&64){Ae.move(P,O,J,xe);return}if(Ae===Ve){i(me,O,J);for(let oe=0;oe<j.length;oe++)Me(j[oe],O,J,ue);i(P.anchor,O,J);return}if(Ae===ta){w(P,O,J);return}if(ue!==2&&ie&1&&U)if(ue===0)U.beforeEnter(me),i(me,O,J),hn(()=>U.enter(me),fe);else{const{leave:oe,delayLeave:De,afterLeave:A}=U,S=()=>{P.ctx.isUnmounted?s(me):i(me,O,J)},$=()=>{me._isLeaving&&me[ei](!0),oe(me,()=>{S(),A&&A()})};De?De(me,S,$):$()}else i(me,O,J)},he=(P,O,J,ue=!1,fe=!1)=>{const{type:me,props:Ae,ref:U,children:j,dynamicChildren:ie,shapeFlag:Ce,patchFlag:oe,dirs:De,cacheIndex:A,memo:S}=P;if(oe===-2&&(fe=!1),U!=null&&(Di(),Yr(U,null,J,P,!0),Ni()),A!=null&&(O.renderCache[A]=void 0),Ce&256){O.ctx.deactivate(P);return}const $=Ce&1&&De,ce=!lr(P);let ge;if(ce&&(ge=Ae&&Ae.onVnodeBeforeUnmount)&&Yn(ge,O,P),Ce&6)Ke(P.component,J,ue);else{if(Ce&128){P.suspense.unmount(J,ue);return}$&&fs(P,null,O,"beforeUnmount"),Ce&64?P.type.remove(P,O,J,xe,ue):ie&&!ie.hasOnce&&(me!==Ve||oe>0&&oe&64)?H(ie,O,J,!1,!0):(me===Ve&&oe&384||!fe&&Ce&16)&&H(j,O,J),ue&&He(P)}const Se=S!=null&&A==null;(ce&&(ge=Ae&&Ae.onVnodeUnmounted)||$||Se)&&hn(()=>{ge&&Yn(ge,O,P),$&&fs(P,null,O,"unmounted"),Se&&(P.el=null)},J)},He=P=>{const{type:O,el:J,anchor:ue,transition:fe}=P;if(O===Ve){rt(J,ue);return}if(O===ta){b(P);return}const me=()=>{s(J),fe&&!fe.persisted&&fe.afterLeave&&fe.afterLeave()};if(P.shapeFlag&1&&fe&&!fe.persisted){const{leave:Ae,delayLeave:U}=fe,j=()=>Ae(J,me);U?U(P.el,me,j):j()}else me()},rt=(P,O)=>{let J;for(;P!==O;)J=d(P),s(P),P=J;s(O)},Ke=(P,O,J)=>{const{bum:ue,scope:fe,job:me,subTree:Ae,um:U,m:j,a:ie}=P;Td(j),Td(ie),ue&&Qo(ue),fe.stop(),me&&(me.flags|=8,he(Ae,P,O,J)),U&&hn(U,O),hn(()=>{P.isUnmounted=!0},O)},H=(P,O,J,ue=!1,fe=!1,me=0)=>{for(let Ae=me;Ae<P.length;Ae++)he(P[Ae],O,J,ue,fe)},N=P=>{if(P.shapeFlag&6)return N(P.component.subTree);if(P.shapeFlag&128)return P.suspense.next();const O=d(P.anchor||P.el),J=O&&O[op];return J?d(J):O};let z=!1;const Q=(P,O,J)=>{let ue;P==null?O._vnode&&(he(O._vnode,null,null,!0),ue=O._vnode.component):M(O._vnode||null,P,O,null,null,null,J),O._vnode=P,z||(z=!0,fd(ue),tp(),z=!1)},xe={p:M,um:he,m:Me,r:He,mt:ee,mc:x,pc:I,pbc:V,n:N,o:t};let be,Je;return e&&([be,Je]=e(xe)),{render:Q,hydrate:be,createApp:E_(Q,be)}}function al({type:t,props:e},n){return n==="svg"&&t==="foreignObject"||n==="mathml"&&t==="annotation-xml"&&e&&e.encoding&&e.encoding.includes("html")?void 0:n}function hs({effect:t,job:e},n){n?(t.flags|=32,e.flags|=4):(t.flags&=-33,e.flags&=-5)}function V_(t,e){return(!t||t&&!t.pendingBranch)&&e&&!e.persisted}function wu(t,e,n=!1){const i=t.children,s=e.children;if(Qe(i)&&Qe(s))for(let r=0;r<i.length;r++){const o=i[r];let a=s[r];a.shapeFlag&1&&!a.dynamicChildren&&((a.patchFlag<=0||a.patchFlag===32)&&(a=s[r]=yi(s[r]),a.el=o.el),!n&&a.patchFlag!==-2&&wu(o,a)),a.type===Va&&(a.patchFlag===-1&&(a=s[r]=yi(a)),a.el=o.el),a.type===on&&!a.el&&(a.el=o.el)}}function z_(t){const e=t.slice(),n=[0];let i,s,r,o,a;const l=t.length;for(i=0;i<l;i++){const c=t[i];if(c!==0){if(s=n[n.length-1],t[s]<c){e[i]=s,n.push(i);continue}for(r=0,o=n.length-1;r<o;)a=r+o>>1,t[n[a]]<c?r=a+1:o=a;c<t[n[r]]&&(r>0&&(e[i]=n[r-1]),n[r]=i)}}for(r=n.length,o=n[r-1];r-- >0;)n[r]=o,o=e[o];return n}function Dp(t){const e=t.subTree.component;if(e)return e.asyncDep&&!e.asyncResolved?e:Dp(e)}function Td(t){if(t)for(let e=0;e<t.length;e++)t[e].flags|=8}function Np(t){if(t.placeholder)return t.placeholder;const e=t.component;return e?Np(e.subTree):null}const Up=t=>t.__isSuspense;function G_(t,e){e&&e.pendingBranch?Qe(t)?e.effects.push(...t):e.effects.push(t):Zg(t)}const Ve=Symbol.for("v-fgt"),Va=Symbol.for("v-txt"),on=Symbol.for("v-cmt"),ta=Symbol.for("v-stc"),Kr=[];let An=null;function X(t=!1){Kr.push(An=t?null:[])}function H_(){Kr.pop(),An=Kr[Kr.length-1]||null}let ao=1;function ga(t,e=!1){ao+=t,t<0&&An&&e&&(An.hasOnce=!0)}function Fp(t){return t.dynamicChildren=ao>0?An||rr:null,H_(),ao>0&&An&&An.push(t),t}function K(t,e,n,i,s,r){return Fp(h(t,e,n,i,s,r,!0))}function Ai(t,e,n,i,s){return Fp(pe(t,e,n,i,s,!0))}function lo(t){return t?t.__v_isVNode===!0:!1}function ys(t,e){return t.type===e.type&&t.key===e.key}const Op=({key:t})=>t??null,na=({ref:t,ref_key:e,ref_for:n})=>(typeof t=="number"&&(t=""+t),t!=null?Ut(t)||kt(t)||st(t)?{i:Qt,r:t,k:e,f:!!n}:t:null);function h(t,e=null,n=null,i=0,s=null,r=t===Ve?0:1,o=!1,a=!1){const l={__v_isVNode:!0,__v_skip:!0,type:t,props:e,key:e&&Op(e),ref:e&&na(e),scopeId:ip,slotScopeIds:null,children:n,component:null,suspense:null,ssContent:null,ssFallback:null,dirs:null,transition:null,el:null,anchor:null,target:null,targetStart:null,targetAnchor:null,staticCount:0,shapeFlag:r,patchFlag:i,dynamicProps:s,dynamicChildren:null,appContext:null,ctx:Qt};return a?(Cu(l,n),r&128&&t.normalize(l)):n&&(l.shapeFlag|=Ut(n)?8:16),ao>0&&!o&&An&&(l.patchFlag>0||r&6)&&l.patchFlag!==32&&An.push(l),l}const pe=W_;function W_(t,e=null,n=null,i=0,s=null,r=!1){if((!t||t===vp)&&(t=on),lo(t)){const a=os(t,e,!0);return n&&Cu(a,n),ao>0&&!r&&An&&(a.shapeFlag&6?An[An.indexOf(t)]=a:An.push(a)),a.patchFlag=-2,a}if(tv(t)&&(t=t.__vccOpts),e){e=$_(e);let{class:a,style:l}=e;a&&!Ut(a)&&(e.class=Ge(a)),Et(l)&&(Ua(l)&&!Qe(l)&&(l=Vt({},l)),e.style=Ci(l))}const o=Ut(t)?1:Up(t)?128:ap(t)?64:Et(t)?4:st(t)?2:0;return h(t,e,n,i,s,o,r,!0)}function $_(t){return t?Ua(t)||wp(t)?Vt({},t):t:null}function os(t,e,n=!1,i=!1){const{props:s,ref:r,patchFlag:o,children:a,transition:l}=t,c=e?X_(s||{},e):s,u={__v_isVNode:!0,__v_skip:!0,type:t.type,props:c,key:c&&Op(c),ref:e&&e.ref?n&&r?Qe(r)?r.concat(na(e)):[r,na(e)]:na(e):r,scopeId:t.scopeId,slotScopeIds:t.slotScopeIds,children:a,target:t.target,targetStart:t.targetStart,targetAnchor:t.targetAnchor,staticCount:t.staticCount,shapeFlag:t.shapeFlag,patchFlag:e&&t.type!==Ve?o===-1?16:o|16:o,dynamicProps:t.dynamicProps,dynamicChildren:t.dynamicChildren,appContext:t.appContext,dirs:t.dirs,transition:l,component:t.component,suspense:t.suspense,ssContent:t.ssContent&&os(t.ssContent),ssFallback:t.ssFallback&&os(t.ssFallback),placeholder:t.placeholder,el:t.el,anchor:t.anchor,ctx:t.ctx,ce:t.ce};return l&&i&&Is(u,l.clone(u)),u}function et(t=" ",e=0){return pe(Va,null,t,e)}function cr(t,e){const n=pe(ta,null,t);return n.staticCount=e,n}function it(t="",e=!1){return e?(X(),Ai(on,null,t)):pe(on,null,t)}function ni(t){return t==null||typeof t=="boolean"?pe(on):Qe(t)?pe(Ve,null,t.slice()):lo(t)?yi(t):pe(Va,null,String(t))}function yi(t){return t.el===null&&t.patchFlag!==-1||t.memo?t:os(t)}function Cu(t,e){let n=0;const{shapeFlag:i}=t;if(e==null)e=null;else if(Qe(e))n=16;else if(typeof e=="object")if(i&65){const s=e.default;s&&(s._c&&(s._d=!1),Cu(t,s()),s._c&&(s._d=!0));return}else{n=32;const s=e._;!s&&!wp(e)?e._ctx=Qt:s===3&&Qt&&(Qt.slots._===1?e._=1:(e._=2,t.patchFlag|=1024))}else st(e)?(e={default:e,_ctx:Qt},n=32):(e=String(e),i&64?(n=16,e=[et(e)]):n=8);t.children=e,t.shapeFlag|=n}function X_(...t){const e={};for(let n=0;n<t.length;n++){const i=t[n];for(const s in i)if(s==="class")e.class!==i.class&&(e.class=Ge([e.class,i.class]));else if(s==="style")e.style=Ci([e.style,i.style]);else if(wa(s)){const r=e[s],o=i[s];o&&r!==o&&!(Qe(r)&&r.includes(o))?e[s]=r?[].concat(r,o):o:o==null&&r==null&&!Ca(s)&&(e[s]=o)}else s!==""&&(e[s]=i[s])}return e}function Yn(t,e,n,i=null){Hn(t,e,7,[n,i])}const q_=yp();let Y_=0;function j_(t,e,n){const i=t.type,s=(e?e.appContext:t.appContext)||q_,r={uid:Y_++,vnode:t,type:i,parent:e,appContext:s,root:null,next:null,subTree:null,effect:null,update:null,job:null,scope:new Dh(!0),render:null,proxy:null,exposed:null,exposeProxy:null,withProxy:null,provides:e?e.provides:Object.create(s.provides),ids:e?e.ids:["",0,0],accessCache:null,renderCache:[],components:null,directives:null,propsOptions:Rp(i,s),emitsOptions:bp(i,s),emit:null,emitted:null,propsDefaults:It,inheritAttrs:i.inheritAttrs,ctx:It,data:It,props:It,attrs:It,slots:It,refs:It,setupState:It,setupContext:null,suspense:n,suspenseId:n?n.pendingId:0,asyncDep:null,asyncResolved:!1,isMounted:!1,isUnmounted:!1,isDeactivated:!1,bc:null,c:null,bm:null,m:null,bu:null,u:null,um:null,bum:null,da:null,a:null,rtg:null,rtc:null,ec:null,sp:null};return r.ctx={_:r},r.root=e?e.root:r,r.emit=A_.bind(null,r),t.ce&&t.ce(r),r}let an=null;const za=()=>an||Qt;let _a,cc;{const t=Da(),e=(n,i)=>{let s;return(s=t[n])||(s=t[n]=[]),s.push(i),r=>{s.length>1?s.forEach(o=>o(r)):s[0](r)}};_a=e("__VUE_INSTANCE_SETTERS__",n=>an=n),cc=e("__VUE_SSR_SETTERS__",n=>co=n)}const Mo=t=>{const e=an;return _a(t),t.scope.on(),()=>{t.scope.off(),_a(e)}},Ad=()=>{an&&an.scope.off(),_a(null)};function Bp(t){return t.vnode.shapeFlag&4}let co=!1;function K_(t,e=!1,n=!1){e&&cc(e);const{props:i,children:s}=t.vnode,r=Bp(t);L_(t,i,r,e),F_(t,s,n||e);const o=r?Z_(t,e):void 0;return e&&cc(!1),o}function Z_(t,e){const n=t.type;t.accessCache=Object.create(null),t.proxy=new Proxy(t.ctx,__);const{setup:i}=n;if(i){Di();const s=t.setupContext=i.length>1?Q_(t):null,r=Mo(t),o=So(i,t,0,[t.props,s]),a=Ah(o);if(Ni(),r(),(a||t.sp)&&!lr(t)&&pp(t),a){if(o.then(Ad,Ad),e)return o.then(l=>{wd(t,l,e)}).catch(l=>{Fa(l,t,0)});t.asyncDep=o}else wd(t,o,e)}else kp(t,e)}function wd(t,e,n){st(e)?t.type.__ssrInlineRender?t.ssrRender=e:t.render=e:Et(e)&&(t.setupState=Jh(e)),kp(t,n)}let Cd;function kp(t,e,n){const i=t.type;if(!t.render){if(!e&&Cd&&!i.render){const s=i.template||Eu(t).template;if(s){const{isCustomElement:r,compilerOptions:o}=t.appContext.config,{delimiters:a,compilerOptions:l}=i,c=Vt(Vt({isCustomElement:r,delimiters:a},o),l);i.render=Cd(s,c)}}t.render=i.render||kn}{const s=Mo(t);Di();try{v_(t)}finally{Ni(),s()}}}const J_={get(t,e){return rn(t,"get",""),t[e]}};function Q_(t){const e=n=>{t.exposed=n||{}};return{attrs:new Proxy(t.attrs,J_),slots:t.slots,emit:t.emit,expose:e}}function Ga(t){return t.exposed?t.exposeProxy||(t.exposeProxy=new Proxy(Jh(Su(t.exposed)),{get(e,n){if(n in e)return e[n];if(n in jr)return jr[n](t)},has(e,n){return n in e||n in jr}})):t.proxy}function ev(t,e=!0){return st(t)?t.displayName||t.name:t.name||e&&t.__name}function tv(t){return st(t)&&"__vccOpts"in t}const Xe=(t,e)=>Xg(t,e,co);function Ru(t,e,n){try{ga(-1);const i=arguments.length;return i===2?Et(e)&&!Qe(e)?lo(e)?pe(t,null,[e]):pe(t,e):pe(t,null,e):(i>3?n=Array.prototype.slice.call(arguments,2):i===3&&lo(n)&&(n=[n]),pe(t,e,n))}finally{ga(1)}}const nv="3.5.33";/**
* @vue/runtime-dom v3.5.33
* (c) 2018-present Yuxi (Evan) You and Vue contributors
* @license MIT
**/let uc;const Rd=typeof window<"u"&&window.trustedTypes;if(Rd)try{uc=Rd.createPolicy("vue",{createHTML:t=>t})}catch{}const Vp=uc?t=>uc.createHTML(t):t=>t,iv="http://www.w3.org/2000/svg",sv="http://www.w3.org/1998/Math/MathML",Mi=typeof document<"u"?document:null,Pd=Mi&&Mi.createElement("template"),rv={insert:(t,e,n)=>{e.insertBefore(t,n||null)},remove:t=>{const e=t.parentNode;e&&e.removeChild(t)},createElement:(t,e,n,i)=>{const s=e==="svg"?Mi.createElementNS(iv,t):e==="mathml"?Mi.createElementNS(sv,t):n?Mi.createElement(t,{is:n}):Mi.createElement(t);return t==="select"&&i&&i.multiple!=null&&s.setAttribute("multiple",i.multiple),s},createText:t=>Mi.createTextNode(t),createComment:t=>Mi.createComment(t),setText:(t,e)=>{t.nodeValue=e},setElementText:(t,e)=>{t.textContent=e},parentNode:t=>t.parentNode,nextSibling:t=>t.nextSibling,querySelector:t=>Mi.querySelector(t),setScopeId(t,e){t.setAttribute(e,"")},insertStaticContent(t,e,n,i,s,r){const o=n?n.previousSibling:e.lastChild;if(s&&(s===r||s.nextSibling))for(;e.insertBefore(s.cloneNode(!0),n),!(s===r||!(s=s.nextSibling)););else{Pd.innerHTML=Vp(i==="svg"?`<svg>${t}</svg>`:i==="mathml"?`<math>${t}</math>`:t);const a=Pd.content;if(i==="svg"||i==="mathml"){const l=a.firstChild;for(;l.firstChild;)a.appendChild(l.firstChild);a.removeChild(l)}e.insertBefore(a,n)}return[o?o.nextSibling:e.firstChild,n?n.previousSibling:e.lastChild]}},Hi="transition",Pr="animation",pr=Symbol("_vtc"),zp={name:String,type:String,css:{type:Boolean,default:!0},duration:[String,Number,Object],enterFromClass:String,enterActiveClass:String,enterToClass:String,appearFromClass:String,appearActiveClass:String,appearToClass:String,leaveFromClass:String,leaveActiveClass:String,leaveToClass:String},Gp=Vt({},up,zp),ov=t=>(t.displayName="Transition",t.props=Gp,t),ll=ov((t,{slots:e})=>Ru(o_,Hp(t),e)),ps=(t,e=[])=>{Qe(t)?t.forEach(n=>n(...e)):t&&t(...e)},Id=t=>t?Qe(t)?t.some(e=>e.length>1):t.length>1:!1;function Hp(t){const e={};for(const F in t)F in zp||(e[F]=t[F]);if(t.css===!1)return e;const{name:n="v",type:i,duration:s,enterFromClass:r=`${n}-enter-from`,enterActiveClass:o=`${n}-enter-active`,enterToClass:a=`${n}-enter-to`,appearFromClass:l=r,appearActiveClass:c=o,appearToClass:u=a,leaveFromClass:f=`${n}-leave-from`,leaveActiveClass:d=`${n}-leave-active`,leaveToClass:p=`${n}-leave-to`}=t,g=av(s),M=g&&g[0],_=g&&g[1],{onBeforeEnter:m,onEnter:v,onEnterCancelled:w,onLeave:b,onLeaveCancelled:L,onBeforeAppear:C=m,onAppear:T=v,onAppearCancelled:x=w}=e,E=(F,Z,ee,G)=>{F._enterCancelled=G,Ji(F,Z?u:a),Ji(F,Z?c:o),ee&&ee()},V=(F,Z)=>{F._isLeaving=!1,Ji(F,f),Ji(F,p),Ji(F,d),Z&&Z()},D=F=>(Z,ee)=>{const G=F?T:v,q=()=>E(Z,F,ee);ps(G,[Z,q]),Ld(()=>{Ji(Z,F?l:r),Jn(Z,F?u:a),Id(G)||Dd(Z,i,M,q)})};return Vt(e,{onBeforeEnter(F){ps(m,[F]),Jn(F,r),Jn(F,o)},onBeforeAppear(F){ps(C,[F]),Jn(F,l),Jn(F,c)},onEnter:D(!1),onAppear:D(!0),onLeave(F,Z){F._isLeaving=!0;const ee=()=>V(F,Z);Jn(F,f),F._enterCancelled?(Jn(F,d),dc(F)):(dc(F),Jn(F,d)),Ld(()=>{F._isLeaving&&(Ji(F,f),Jn(F,p),Id(b)||Dd(F,i,_,ee))}),ps(b,[F,ee])},onEnterCancelled(F){E(F,!1,void 0,!0),ps(w,[F])},onAppearCancelled(F){E(F,!0,void 0,!0),ps(x,[F])},onLeaveCancelled(F){V(F),ps(L,[F])}})}function av(t){if(t==null)return null;if(Et(t))return[cl(t.enter),cl(t.leave)];{const e=cl(t);return[e,e]}}function cl(t){return dg(t)}function Jn(t,e){e.split(/\s+/).forEach(n=>n&&t.classList.add(n)),(t[pr]||(t[pr]=new Set)).add(e)}function Ji(t,e){e.split(/\s+/).forEach(i=>i&&t.classList.remove(i));const n=t[pr];n&&(n.delete(e),n.size||(t[pr]=void 0))}function Ld(t){requestAnimationFrame(()=>{requestAnimationFrame(t)})}let lv=0;function Dd(t,e,n,i){const s=t._endId=++lv,r=()=>{s===t._endId&&i()};if(n!=null)return setTimeout(r,n);const{type:o,timeout:a,propCount:l}=Wp(t,e);if(!o)return i();const c=o+"end";let u=0;const f=()=>{t.removeEventListener(c,d),r()},d=p=>{p.target===t&&++u>=l&&f()};setTimeout(()=>{u<l&&f()},a+1),t.addEventListener(c,d)}function Wp(t,e){const n=window.getComputedStyle(t),i=g=>(n[g]||"").split(", "),s=i(`${Hi}Delay`),r=i(`${Hi}Duration`),o=Nd(s,r),a=i(`${Pr}Delay`),l=i(`${Pr}Duration`),c=Nd(a,l);let u=null,f=0,d=0;e===Hi?o>0&&(u=Hi,f=o,d=r.length):e===Pr?c>0&&(u=Pr,f=c,d=l.length):(f=Math.max(o,c),u=f>0?o>c?Hi:Pr:null,d=u?u===Hi?r.length:l.length:0);const p=u===Hi&&/\b(?:transform|all)(?:,|$)/.test(i(`${Hi}Property`).toString());return{type:u,timeout:f,propCount:d,hasTransform:p}}function Nd(t,e){for(;t.length<e.length;)t=t.concat(t);return Math.max(...e.map((n,i)=>Ud(n)+Ud(t[i])))}function Ud(t){return t==="auto"?0:Number(t.slice(0,-1).replace(",","."))*1e3}function dc(t){return(t?t.ownerDocument:document).body.offsetHeight}function cv(t,e,n){const i=t[pr];i&&(e=(e?[e,...i]:[...i]).join(" ")),e==null?t.removeAttribute("class"):n?t.setAttribute("class",e):t.className=e}const va=Symbol("_vod"),$p=Symbol("_vsh"),uv={name:"show",beforeMount(t,{value:e},{transition:n}){t[va]=t.style.display==="none"?"":t.style.display,n&&e?n.beforeEnter(t):Ir(t,e)},mounted(t,{value:e},{transition:n}){n&&e&&n.enter(t)},updated(t,{value:e,oldValue:n},{transition:i}){!e!=!n&&(i?e?(i.beforeEnter(t),Ir(t,!0),i.enter(t)):i.leave(t,()=>{Ir(t,!1)}):Ir(t,e))},beforeUnmount(t,{value:e}){Ir(t,e)}};function Ir(t,e){t.style.display=e?t[va]:"none",t[$p]=!e}const dv=Symbol(""),fv=/(?:^|;)\s*display\s*:/;function hv(t,e,n){const i=t.style,s=Ut(n);let r=!1;if(n&&!s){if(e)if(Ut(e))for(const o of e.split(";")){const a=o.slice(0,o.indexOf(":")).trim();n[a]==null&&zr(i,a,"")}else for(const o in e)n[o]==null&&zr(i,o,"");for(const o in n){o==="display"&&(r=!0);const a=n[o];a!=null?mv(t,o,!Ut(e)&&e?e[o]:void 0,a)||zr(i,o,a):zr(i,o,"")}}else if(s){if(e!==n){const o=i[dv];o&&(n+=";"+o),i.cssText=n,r=fv.test(n)}}else e&&t.removeAttribute("style");va in t&&(t[va]=r?i.display:"",t[$p]&&(i.display="none"))}const Fd=/\s*!important$/;function zr(t,e,n){if(Qe(n))n.forEach(i=>zr(t,e,i));else if(n==null&&(n=""),e.startsWith("--"))t.setProperty(e,n);else{const i=pv(t,e);Fd.test(n)?t.setProperty(cs(i),n.replace(Fd,""),"important"):t[i]=n}}const Od=["Webkit","Moz","ms"],ul={};function pv(t,e){const n=ul[e];if(n)return n;let i=gn(e);if(i!=="filter"&&i in t)return ul[e]=i;i=Ia(i);for(let s=0;s<Od.length;s++){const r=Od[s]+i;if(r in t)return ul[e]=r}return e}function mv(t,e,n,i){return t.tagName==="TEXTAREA"&&(e==="width"||e==="height")&&Ut(i)&&n===i}const Bd="http://www.w3.org/1999/xlink";function kd(t,e,n,i,s,r=_g(e)){i&&e.startsWith("xlink:")?n==null?t.removeAttributeNS(Bd,e.slice(6,e.length)):t.setAttributeNS(Bd,e,n):n==null||r&&!Ph(n)?t.removeAttribute(e):t.setAttribute(e,r?"":Cn(n)?String(n):n)}function Vd(t,e,n,i,s){if(e==="innerHTML"||e==="textContent"){n!=null&&(t[e]=e==="innerHTML"?Vp(n):n);return}const r=t.tagName;if(e==="value"&&r!=="PROGRESS"&&!r.includes("-")){const a=r==="OPTION"?t.getAttribute("value")||"":t.value,l=n==null?t.type==="checkbox"?"on":"":String(n);(a!==l||!("_value"in t))&&(t.value=l),n==null&&t.removeAttribute(e),t._value=n;return}let o=!1;if(n===""||n==null){const a=typeof t[e];a==="boolean"?n=Ph(n):n==null&&a==="string"?(n="",o=!0):a==="number"&&(n=0,o=!0)}try{t[e]=n}catch{}o&&t.removeAttribute(s||e)}function ns(t,e,n,i){t.addEventListener(e,n,i)}function gv(t,e,n,i){t.removeEventListener(e,n,i)}const zd=Symbol("_vei");function _v(t,e,n,i,s=null){const r=t[zd]||(t[zd]={}),o=r[e];if(i&&o)o.value=i;else{const[a,l]=vv(e);if(i){const c=r[e]=Mv(i,s);ns(t,a,c,l)}else o&&(gv(t,a,o,l),r[e]=void 0)}}const Gd=/(?:Once|Passive|Capture)$/;function vv(t){let e;if(Gd.test(t)){e={};let i;for(;i=t.match(Gd);)t=t.slice(0,t.length-i[0].length),e[i[0].toLowerCase()]=!0}return[t[2]===":"?t.slice(3):cs(t.slice(2)),e]}let dl=0;const xv=Promise.resolve(),Sv=()=>dl||(xv.then(()=>dl=0),dl=Date.now());function Mv(t,e){const n=i=>{if(!i._vts)i._vts=Date.now();else if(i._vts<=n.attached)return;Hn(yv(i,n.value),e,5,[i])};return n.value=t,n.attached=Sv(),n}function yv(t,e){if(Qe(e)){const n=t.stopImmediatePropagation;return t.stopImmediatePropagation=()=>{n.call(t),t._stopped=!0},e.map(i=>s=>!s._stopped&&i&&i(s))}else return e}const Hd=t=>t.charCodeAt(0)===111&&t.charCodeAt(1)===110&&t.charCodeAt(2)>96&&t.charCodeAt(2)<123,bv=(t,e,n,i,s,r)=>{const o=s==="svg";e==="class"?cv(t,i,o):e==="style"?hv(t,n,i):wa(e)?Ca(e)||_v(t,e,n,i,r):(e[0]==="."?(e=e.slice(1),!0):e[0]==="^"?(e=e.slice(1),!1):Ev(t,e,i,o))?(Vd(t,e,i),!t.tagName.includes("-")&&(e==="value"||e==="checked"||e==="selected")&&kd(t,e,i,o,r,e!=="value")):t._isVueCE&&(Tv(t,e)||t._def.__asyncLoader&&(/[A-Z]/.test(e)||!Ut(i)))?Vd(t,gn(e),i,r,e):(e==="true-value"?t._trueValue=i:e==="false-value"&&(t._falseValue=i),kd(t,e,i,o))};function Ev(t,e,n,i){if(i)return!!(e==="innerHTML"||e==="textContent"||e in t&&Hd(e)&&st(n));if(e==="spellcheck"||e==="draggable"||e==="translate"||e==="autocorrect"||e==="sandbox"&&t.tagName==="IFRAME"||e==="form"||e==="list"&&t.tagName==="INPUT"||e==="type"&&t.tagName==="TEXTAREA")return!1;if(e==="width"||e==="height"){const s=t.tagName;if(s==="IMG"||s==="VIDEO"||s==="CANVAS"||s==="SOURCE")return!1}return Hd(e)&&Ut(n)?!1:e in t}function Tv(t,e){const n=t._def.props;if(!n)return!1;const i=gn(e);return Array.isArray(n)?n.some(s=>gn(s)===i):Object.keys(n).some(s=>gn(s)===i)}const Xp=new WeakMap,qp=new WeakMap,xa=Symbol("_moveCb"),Wd=Symbol("_enterCb"),Av=t=>(delete t.props.mode,t),wv=Av({name:"TransitionGroup",props:Vt({},Gp,{tag:String,moveClass:String}),setup(t,{slots:e}){const n=za(),i=cp();let s,r;return gp(()=>{if(!s.length)return;const o=t.moveClass||`${t.name||"v"}-move`;if(!Lv(s[0].el,n.vnode.el,o)){s=[];return}s.forEach(Rv),s.forEach(Pv);const a=s.filter(Iv);dc(n.vnode.el),a.forEach(l=>{const c=l.el,u=c.style;Jn(c,o),u.transform=u.webkitTransform=u.transitionDuration="";const f=c[xa]=d=>{d&&d.target!==c||(!d||d.propertyName.endsWith("transform"))&&(c.removeEventListener("transitionend",f),c[xa]=null,Ji(c,o))};c.addEventListener("transitionend",f)}),s=[]}),()=>{const o=pt(t),a=Hp(o);let l=o.tag||Ve;if(s=[],r)for(let c=0;c<r.length;c++){const u=r[c];u.el&&u.el instanceof Element&&(s.push(u),Is(u,oo(u,a,i,n)),Xp.set(u,Yp(u.el)))}r=e.default?yu(e.default()):[];for(let c=0;c<r.length;c++){const u=r[c];u.key!=null&&Is(u,oo(u,a,i,n))}return pe(l,null,r)}}}),Cv=wv;function Rv(t){const e=t.el;e[xa]&&e[xa](),e[Wd]&&e[Wd]()}function Pv(t){qp.set(t,Yp(t.el))}function Iv(t){const e=Xp.get(t),n=qp.get(t),i=e.left-n.left,s=e.top-n.top;if(i||s){const r=t.el,o=r.style,a=r.getBoundingClientRect();let l=1,c=1;return r.offsetWidth&&(l=a.width/r.offsetWidth),r.offsetHeight&&(c=a.height/r.offsetHeight),(!Number.isFinite(l)||l===0)&&(l=1),(!Number.isFinite(c)||c===0)&&(c=1),Math.abs(l-1)<.01&&(l=1),Math.abs(c-1)<.01&&(c=1),o.transform=o.webkitTransform=`translate(${i/l}px,${s/c}px)`,o.transitionDuration="0s",t}}function Yp(t){const e=t.getBoundingClientRect();return{left:e.left,top:e.top}}function Lv(t,e,n){const i=t.cloneNode(),s=t[pr];s&&s.forEach(a=>{a.split(/\s+/).forEach(l=>l&&i.classList.remove(l))}),n.split(/\s+/).forEach(a=>a&&i.classList.add(a)),i.style.display="none";const r=e.nodeType===1?e:e.parentNode;r.appendChild(i);const{hasTransform:o}=Wp(i);return r.removeChild(i),o}const mr=t=>{const e=t.props["onUpdate:modelValue"]||!1;return Qe(e)?n=>Qo(e,n):e};function Dv(t){t.target.composing=!0}function $d(t){const e=t.target;e.composing&&(e.composing=!1,e.dispatchEvent(new Event("input")))}const Pi=Symbol("_assign");function Xd(t,e,n){return e&&(t=t.trim()),n&&(t=La(t)),t}const Wt={created(t,{modifiers:{lazy:e,trim:n,number:i}},s){t[Pi]=mr(s);const r=i||s.props&&s.props.type==="number";ns(t,e?"change":"input",o=>{o.target.composing||t[Pi](Xd(t.value,n,r))}),(n||r)&&ns(t,"change",()=>{t.value=Xd(t.value,n,r)}),e||(ns(t,"compositionstart",Dv),ns(t,"compositionend",$d),ns(t,"change",$d))},mounted(t,{value:e}){t.value=e??""},beforeUpdate(t,{value:e,oldValue:n,modifiers:{lazy:i,trim:s,number:r}},o){if(t[Pi]=mr(o),t.composing)return;const a=(r||t.type==="number")&&!/^0\d/.test(t.value)?La(t.value):t.value,l=e??"";if(a===l)return;const c=t.getRootNode();(c instanceof Document||c instanceof ShadowRoot)&&c.activeElement===t&&t.type!=="range"&&(i&&e===n||s&&t.value.trim()===l)||(t.value=l)}},fc={deep:!0,created(t,e,n){t[Pi]=mr(n),ns(t,"change",()=>{const i=t._modelValue,s=uo(t),r=t.checked,o=t[Pi];if(Qe(i)){const a=hu(i,s),l=a!==-1;if(r&&!l)o(i.concat(s));else if(!r&&l){const c=[...i];c.splice(a,1),o(c)}}else if(yr(i)){const a=new Set(i);r?a.add(s):a.delete(s),o(a)}else o(jp(t,r))})},mounted:qd,beforeUpdate(t,e,n){t[Pi]=mr(n),qd(t,e,n)}};function qd(t,{value:e,oldValue:n},i){t._modelValue=e;let s;if(Qe(e))s=hu(e,i.props.value)>-1;else if(yr(e))s=e.has(i.props.value);else{if(e===n)return;s=br(e,jp(t,!0))}t.checked!==s&&(t.checked=s)}const Zr={deep:!0,created(t,{value:e,modifiers:{number:n}},i){const s=yr(e);ns(t,"change",()=>{const r=Array.prototype.filter.call(t.options,o=>o.selected).map(o=>n?La(uo(o)):uo(o));t[Pi](t.multiple?s?new Set(r):r:r[0]),t._assigning=!0,Ps(()=>{t._assigning=!1})}),t[Pi]=mr(i)},mounted(t,{value:e}){Yd(t,e)},beforeUpdate(t,e,n){t[Pi]=mr(n)},updated(t,{value:e}){t._assigning||Yd(t,e)}};function Yd(t,e){const n=t.multiple,i=Qe(e);if(!(n&&!i&&!yr(e))){for(let s=0,r=t.options.length;s<r;s++){const o=t.options[s],a=uo(o);if(n)if(i){const l=typeof a;l==="string"||l==="number"?o.selected=e.some(c=>String(c)===String(a)):o.selected=hu(e,a)>-1}else o.selected=e.has(a);else if(br(uo(o),e)){t.selectedIndex!==s&&(t.selectedIndex=s);return}}!n&&t.selectedIndex!==-1&&(t.selectedIndex=-1)}}function uo(t){return"_value"in t?t._value:t.value}function jp(t,e){const n=e?"_trueValue":"_falseValue";return n in t?t[n]:e}const Nv=["ctrl","shift","alt","meta"],Uv={stop:t=>t.stopPropagation(),prevent:t=>t.preventDefault(),self:t=>t.target!==t.currentTarget,ctrl:t=>!t.ctrlKey,shift:t=>!t.shiftKey,alt:t=>!t.altKey,meta:t=>!t.metaKey,left:t=>"button"in t&&t.button!==0,middle:t=>"button"in t&&t.button!==1,right:t=>"button"in t&&t.button!==2,exact:(t,e)=>Nv.some(n=>t[`${n}Key`]&&!e.includes(n))},ia=(t,e)=>{if(!t)return t;const n=t._withMods||(t._withMods={}),i=e.join(".");return n[i]||(n[i]=(s,...r)=>{for(let o=0;o<e.length;o++){const a=Uv[e[o]];if(a&&a(s,e))return}return t(s,...r)})},Fv={esc:"escape",space:" ",up:"arrow-up",left:"arrow-left",right:"arrow-right",down:"arrow-down",delete:"backspace"},Ov=(t,e)=>{const n=t._withKeys||(t._withKeys={}),i=e.join(".");return n[i]||(n[i]=s=>{if(!("key"in s))return;const r=cs(s.key);if(e.some(o=>o===r||Fv[o]===r))return t(s)})},Bv=Vt({patchProp:bv},rv);let jd;function kv(){return jd||(jd=B_(Bv))}const Vv=(...t)=>{const e=kv().createApp(...t),{mount:n}=e;return e.mount=i=>{const s=Gv(i);if(!s)return;const r=e._component;!st(r)&&!r.render&&!r.template&&(r.template=s.innerHTML),s.nodeType===1&&(s.textContent="");const o=n(s,!1,zv(s));return s instanceof Element&&(s.removeAttribute("v-cloak"),s.setAttribute("data-v-app","")),o},e};function zv(t){if(t instanceof SVGElement)return"svg";if(typeof MathMLElement=="function"&&t instanceof MathMLElement)return"mathml"}function Gv(t){return Ut(t)?document.querySelector(t):t}var Hv=!1;/*!
 * pinia v2.3.1
 * (c) 2025 Eduardo San Martin Morote
 * @license MIT
 */let Kp;const Ha=t=>Kp=t,Zp=Symbol();function hc(t){return t&&typeof t=="object"&&Object.prototype.toString.call(t)==="[object Object]"&&typeof t.toJSON!="function"}var Jr;(function(t){t.direct="direct",t.patchObject="patch object",t.patchFunction="patch function"})(Jr||(Jr={}));function Wv(){const t=Nh(!0),e=t.run(()=>Ie({}));let n=[],i=[];const s=Su({install(r){Ha(s),s._a=r,r.provide(Zp,s),r.config.globalProperties.$pinia=s,i.forEach(o=>n.push(o)),i=[]},use(r){return!this._a&&!Hv?i.push(r):n.push(r),this},_p:n,_a:null,_e:t,_s:new Map,state:e});return s}const Jp=()=>{};function Kd(t,e,n,i=Jp){t.push(e);const s=()=>{const r=t.indexOf(e);r>-1&&(t.splice(r,1),i())};return!n&&Uh()&&xg(s),s}function ks(t,...e){t.slice().forEach(n=>{n(...e)})}const $v=t=>t(),Zd=Symbol(),fl=Symbol();function pc(t,e){t instanceof Map&&e instanceof Map?e.forEach((n,i)=>t.set(i,n)):t instanceof Set&&e instanceof Set&&e.forEach(t.add,t);for(const n in e){if(!e.hasOwnProperty(n))continue;const i=e[n],s=t[n];hc(s)&&hc(i)&&t.hasOwnProperty(n)&&!kt(i)&&!Ri(i)?t[n]=pc(s,i):t[n]=i}return t}const Xv=Symbol();function qv(t){return!hc(t)||!t.hasOwnProperty(Xv)}const{assign:Qi}=Object;function Yv(t){return!!(kt(t)&&t.effect)}function jv(t,e,n,i){const{state:s,actions:r,getters:o}=e,a=n.state.value[t];let l;function c(){a||(n.state.value[t]=s?s():{});const u=Gg(n.state.value[t]);return Qi(u,r,Object.keys(o||{}).reduce((f,d)=>(f[d]=Su(Xe(()=>{Ha(n);const p=n._s.get(t);return o[d].call(p,p)})),f),{}))}return l=Qp(t,c,e,n,i,!0),l}function Qp(t,e,n={},i,s,r){let o;const a=Qi({actions:{}},n),l={deep:!0};let c,u,f=[],d=[],p;const g=i.state.value[t];!r&&!g&&(i.state.value[t]={});let M;function _(x){let E;c=u=!1,typeof x=="function"?(x(i.state.value[t]),E={type:Jr.patchFunction,storeId:t,events:p}):(pc(i.state.value[t],x),E={type:Jr.patchObject,payload:x,storeId:t,events:p});const V=M=Symbol();Ps().then(()=>{M===V&&(c=!0)}),u=!0,ks(f,E,i.state.value[t])}const m=r?function(){const{state:E}=n,V=E?E():{};this.$patch(D=>{Qi(D,V)})}:Jp;function v(){o.stop(),f=[],d=[],i._s.delete(t)}const w=(x,E="")=>{if(Zd in x)return x[fl]=E,x;const V=function(){Ha(i);const D=Array.from(arguments),F=[],Z=[];function ee(k){F.push(k)}function G(k){Z.push(k)}ks(d,{args:D,name:V[fl],store:L,after:ee,onError:G});let q;try{q=x.apply(this&&this.$id===t?this:L,D)}catch(k){throw ks(Z,k),k}return q instanceof Promise?q.then(k=>(ks(F,k),k)).catch(k=>(ks(Z,k),Promise.reject(k))):(ks(F,q),q)};return V[Zd]=!0,V[fl]=E,V},b={_p:i,$id:t,$onAction:Kd.bind(null,d),$patch:_,$reset:m,$subscribe(x,E={}){const V=Kd(f,x,E.detached,()=>D()),D=o.run(()=>zn(()=>i.state.value[t],F=>{(E.flush==="sync"?u:c)&&x({storeId:t,type:Jr.direct,events:p},F)},Qi({},l,E)));return V},$dispose:v},L=xo(b);i._s.set(t,L);const T=(i._a&&i._a.runWithContext||$v)(()=>i._e.run(()=>(o=Nh()).run(()=>e({action:w}))));for(const x in T){const E=T[x];if(kt(E)&&!Yv(E)||Ri(E))r||(g&&qv(E)&&(kt(E)?E.value=g[x]:pc(E,g[x])),i.state.value[t][x]=E);else if(typeof E=="function"){const V=w(E,x);T[x]=V,a.actions[x]=E}}return Qi(L,T),Qi(pt(L),T),Object.defineProperty(L,"$state",{get:()=>i.state.value[t],set:x=>{_(E=>{Qi(E,x)})}}),i._p.forEach(x=>{Qi(L,o.run(()=>x({store:L,app:i._a,pinia:i,options:a})))}),g&&r&&n.hydrate&&n.hydrate(L.$state,g),c=!0,u=!0,L}/*! #__NO_SIDE_EFFECTS__ */function Wa(t,e,n){let i,s;const r=typeof e=="function";typeof t=="string"?(i=t,s=r?n:e):(s=t,i=t.id);function o(a,l){const c=Jg();return a=a||(c?ai(Zp,null):null),a&&Ha(a),a=Kp,a._s.has(i)||(r?Qp(i,e,s,a):jv(i,s,a)),a._s.get(i)}return o.$id=i,o}function Kv(t){return typeof t=="object"&&t!==null}function Jd(t,e){return t=Kv(t)?t:Object.create(null),new Proxy(t,{get(n,i,s){return i==="key"?Reflect.get(n,i,s):Reflect.get(n,i,s)||Reflect.get(e,i,s)}})}function Zv(t,e){return e.reduce((n,i)=>n==null?void 0:n[i],t)}function Jv(t,e,n){return e.slice(0,-1).reduce((i,s)=>/^(__proto__)$/.test(s)?{}:i[s]=i[s]||{},t)[e[e.length-1]]=n,t}function Qv(t,e){return e.reduce((n,i)=>{const s=i.split(".");return Jv(n,s,Zv(t,s))},{})}function e0(t,e){return n=>{var i;try{const{storage:s=localStorage,beforeRestore:r=void 0,afterRestore:o=void 0,serializer:a={serialize:JSON.stringify,deserialize:JSON.parse},key:l=e.$id,paths:c=null,debug:u=!1}=n;return{storage:s,beforeRestore:r,afterRestore:o,serializer:a,key:((i=t.key)!=null?i:f=>f)(typeof l=="string"?l:l(e.$id)),paths:c,debug:u}}catch(s){return n.debug&&console.error("[pinia-plugin-persistedstate]",s),null}}}function Qd(t,{storage:e,serializer:n,key:i,debug:s}){try{const r=e==null?void 0:e.getItem(i);r&&t.$patch(n==null?void 0:n.deserialize(r))}catch(r){s&&console.error("[pinia-plugin-persistedstate]",r)}}function ef(t,{storage:e,serializer:n,key:i,paths:s,debug:r}){try{const o=Array.isArray(s)?Qv(t,s):t;e.setItem(i,n.serialize(o))}catch(o){r&&console.error("[pinia-plugin-persistedstate]",o)}}function t0(t={}){return e=>{const{auto:n=!1}=t,{options:{persist:i=n},store:s,pinia:r}=e;if(!i)return;if(!(s.$id in r.state.value)){const a=r._s.get(s.$id.replace("__hot:",""));a&&Promise.resolve().then(()=>a.$persist());return}const o=(Array.isArray(i)?i.map(a=>Jd(a,t)):[Jd(i,t)]).map(e0(t,s)).filter(Boolean);s.$persist=()=>{o.forEach(a=>{ef(s.$state,a)})},s.$hydrate=({runHooks:a=!0}={})=>{o.forEach(l=>{const{beforeRestore:c,afterRestore:u}=l;a&&(c==null||c(e)),Qd(s,l),a&&(u==null||u(e))})},o.forEach(a=>{const{beforeRestore:l,afterRestore:c}=a;l==null||l(e),Qd(s,a),c==null||c(e),s.$subscribe((u,f)=>{ef(f,a)},{detached:!0})})}}var n0=t0();const Er=Wa("hardware",()=>{const t=Ie(!1),e=Ie({gimbal:{yaw:0,pitch:0,roll:0,enabled:!1},lift:{position_mm:0,target_mm:0,enabled:!1},chassis:{speed:0,steering:0,gear:"P",battery_voltage:0,battery_soc:0,odom_x:0,odom_y:0,odom_theta:0},timestamp:0}),n=Ie(!1),i=Ie(null),s=Ie([]),r=Xe(()=>e.value.gimbal),o=Xe(()=>e.value.lift),a=Xe(()=>e.value.chassis);function l(g){e.value={...e.value,...g}}function c(g){t.value=g}function u(g){n.value=g}function f(g){i.value=g}function d(g,M="info"){const _=new Date().toLocaleTimeString();s.value.push({time:_,message:g,level:M}),s.value.length>500&&s.value.shift()}function p(){s.value=[]}return{connected:t,state:e,sequenceRunning:n,selectedSequenceFile:i,logs:s,gimbal:r,lift:o,chassis:a,updateState:l,setConnected:c,setSequenceRunning:u,setSelectedSequenceFile:f,addLog:d,clearLogs:p}},{persist:{paths:["selectedSequenceFile"]}}),Pu="simplecar_auth_token";function $a(){return localStorage.getItem(Pu)}function i0(t){localStorage.setItem(Pu,t)}function s0(){localStorage.removeItem(Pu)}function em(t="请输入访问 token"){const e=window.prompt(t,$a()||""),n=e==null?void 0:e.trim();return n?(i0(n),n):null}async function r0(){try{const t=await fetch("/api/auth/status",{cache:"no-store"});return t.ok?{required:!!(await t.json()).required}:{required:!1}}catch{return{required:!1}}}function tf(t={}){const e=new Headers(t.headers),n=$a();return n&&!e.has("Authorization")&&e.set("Authorization",`Bearer ${n}`),{...t,headers:e}}async function rs(t,e={}){let n=await fetch(t,tf(e));return n.status!==401||(s0(),!em("Token 已失效，请重新输入"))||(n=await fetch(t,tf(e))),n}function nf(t){const e=Math.floor(t/60),n=Math.floor(t%60);return`${e.toString().padStart(2,"0")}:${n.toString().padStart(2,"0")}`}function jn(t){return{pid:null,pgid:null,name:t,alive:!1,start_time:null}}const tm=Wa("sensors",()=>{const t=Ie("simulation"),e=Ie(!0),n=Ie({pid:null,pgid:null,name:"roscore",alive:!1,start_time:null}),i=Ie({sensorgps:{name:"sensorgps",package:"sensorgps",launch:"sensorgps.launch",status:"stopped",process:jn("sensorgps"),topics:[]},camera_publisher:{name:"camera_publisher",package:"opencv_camera_publisher",launch:"camera_publisher.launch",status:"stopped",process:jn("camera_publisher"),topics:[]},zed2:{name:"zed2",package:"zed_wrapper",launch:"zed2.launch",status:"stopped",process:jn("zed2"),topics:[]},camera_compress:{name:"camera_compress",package:"opencv_camera_publisher",launch:"camera_compress.launch",status:"stopped",process:jn("camera_compress"),topics:[]},livox:{name:"livox",package:"livox_ros_driver2",launch:"rviz_HAP.launch",status:"stopped",process:jn("livox"),topics:[]}}),s=Ie("idle"),r=Ie(jn("kitti_recorder")),o=Ie(jn("rosbag_play")),a=Ie([]),l=Ie([]),c=Ie(null),u=Ie(null),f=Ie(null),d=Ie(!1),p=Ie(null),g=Ie(Date.now()),M=Ie(null),_=Ie(0),m=Ie(null),v=Ie(0),w=Ie(null),b=Ie([]),L=Ie([]),C=Ie(new Set),T=Ie(new Set),x=Xe(()=>t.value==="simulation"),E=Xe(()=>t.value==="real"),V=Xe(()=>s.value==="recording"),D=Xe(()=>s.value==="replaying"),F=Xe(()=>Object.values(i.value).filter(j=>j.status==="running").length),Z=Xe(()=>Object.keys(i.value).length),ee=Xe(()=>n.value.alive||F.value>0),G=Xe(()=>p.value!==null),q=Xe(()=>{const j={};return Object.values(i.value).forEach(ie=>{const Ce=ie.package;j[Ce]||(j[Ce]=[]),j[Ce].push(ie)}),j}),k=Xe(()=>b.value.filter(j=>j.alive).length),I=Xe(()=>L.value.length),R=Xe(()=>V.value?"录制中":D.value?"回放中":ee.value?"运行中":"已停止"),re=Xe(()=>V.value?"status-recording":D.value?"status-replaying":ee.value?"status-running":"status-stopped"),Me=Xe(()=>V.value&&M.value?nf(_.value):v.value>0?nf(v.value):null);function he(j){if(j){if(j.mode&&(t.value=j.mode),j.available!==void 0&&(e.value=j.available),j.error_message!==void 0&&(f.value=j.error_message),j.roscore&&(n.value={...n.value,...j.roscore}),j.nodes)for(const[ie,Ce]of Object.entries(j.nodes))i.value[ie]&&(i.value[ie]={...i.value[ie],...Ce});j.record_status&&H(j.record_status),j.record_process&&(r.value={...r.value,...j.record_process}),j.replay_process&&(o.value={...o.value,...j.replay_process}),j.bag_files&&(a.value=j.bag_files),j.ros_nodes&&(b.value=j.ros_nodes),j.ros_topics&&(L.value=j.ros_topics),j.system_resources&&(w.value=j.system_resources),g.value=Date.now()}}function He(j){d.value=j}function rt(j){p.value=j,d.value=j!==null}function Ke(j,ie){i.value[j]&&(i.value[j].status=ie)}function H(j){const ie=s.value;s.value=j,j==="recording"?(ie!=="recording"||!m.value)&&N():ie==="recording"&&z()}function N(){v.value=0,M.value=Date.now(),_.value=0,m.value=setInterval(()=>{M.value&&(_.value=Math.floor((Date.now()-M.value)/1e3))},1e3)}function z(){m.value&&(clearInterval(m.value),m.value=null),_.value>0&&(v.value=_.value),M.value=null,_.value=0}function Q(){v.value=0,_.value=0,M.value=null,m.value&&(clearInterval(m.value),m.value=null)}function xe(){f.value=null}function be(){t.value="simulation",e.value=!0,n.value={pid:null,pgid:null,name:"roscore",alive:!1,start_time:null};for(const j of Object.keys(i.value))i.value[j].status="stopped",i.value[j].process=jn(j);H("idle"),r.value=jn("kitti_recorder"),o.value=jn("rosbag_play"),f.value=null,d.value=!1,p.value=null,b.value=[],L.value=[],C.value.clear(),T.value.clear(),Q()}function Je(j){C.value.has(j)?C.value.delete(j):C.value.add(j)}function P(j){return C.value.has(j)}function O(j){T.value.has(j)?T.value.delete(j):T.value.add(j)}function J(j){return T.value.has(j)}function ue(j){l.value=j}function fe(j){c.value=j,j?U(j):u.value=null}function me(j){u.value=j}async function Ae(){try{const j=await rs("/api/recordings/folders");if(j.ok){const ie=await j.json();ue(ie.folders)}}catch(j){console.error("Failed to fetch recording folders:",j)}}async function U(j){try{const ie=await rs(`/api/recordings/folder/${encodeURIComponent(j)}`);if(ie.ok){const Ce=await ie.json();me(Ce)}}catch(ie){console.error("Failed to fetch folder contents:",ie)}}return{mode:t,available:e,roscore:n,nodes:i,recordStatus:s,recordProcess:r,replayProcess:o,bagFiles:a,recordingFolders:l,selectedFolder:c,folderContents:u,errorMessage:f,loading:d,pendingCommand:p,lastUpdate:g,recordingStartTime:M,recordingDuration:_,lastRecordingDuration:v,systemResources:w,rosNodes:b,rosTopics:L,expandedNodes:C,expandedTopics:T,isSimulation:x,isReal:E,isRecording:V,isReplaying:D,runningNodesCount:F,totalNodesCount:Z,hasAnyRunning:ee,isCommandPending:G,statusText:R,statusClass:re,recordingDurationText:Me,groupedNodes:q,runningRosNodesCount:k,activeTopicsCount:I,updateStatus:he,setLoading:He,setPendingCommand:rt,setNodeStatus:Ke,setRecordStatus:H,startRecordingTimer:N,stopRecordingTimer:z,clearRecordingDuration:Q,clearError:xe,reset:be,toggleNodeExpand:Je,isNodeExpanded:P,toggleTopicExpand:O,isTopicExpanded:J,setRecordingFolders:ue,selectFolder:fe,setFolderContents:me,fetchRecordingFolders:Ae,fetchFolderContents:U}}),o0=1e3,a0=3e4;class l0{constructor(){Gi(this,"ws",null);Gi(this,"connected",Ie(!1));Gi(this,"reconnectTimer",null);Gi(this,"reconnectAttempts",0);Gi(this,"messageHandlers",new Map);Gi(this,"intentionallyClosed",!1);Gi(this,"authRequired",!1)}setAuthRequired(e){this.authRequired=e}connect(){var n,i;if(((n=this.ws)==null?void 0:n.readyState)===WebSocket.OPEN||((i=this.ws)==null?void 0:i.readyState)===WebSocket.CONNECTING)return;this.intentionallyClosed=!1;const e=`ws://${window.location.host}/ws`;this.ws=new WebSocket(e),this.ws.onopen=()=>{if(console.log("WebSocket connected"),this.connected.value=!0,this.reconnectAttempts=0,this.authRequired){const s=$a();s&&this.send("auth",{token:s})}this.emit("connected",void 0)},this.ws.onclose=()=>{console.log("WebSocket disconnected"),this.connected.value=!1,this.emit("disconnected",void 0),!this.intentionallyClosed&&this.scheduleReconnect()},this.ws.onerror=s=>{console.error("WebSocket error:",s),this.emit("error",s)},this.ws.onmessage=s=>{try{const r=JSON.parse(s.data);this.handleMessage(r)}catch(r){console.error("Parse message error:",r)}}}scheduleReconnect(){const e=Math.min(o0*2**this.reconnectAttempts,a0);this.reconnectAttempts+=1,this.reconnectTimer&&clearTimeout(this.reconnectTimer),this.reconnectTimer=setTimeout(()=>{this.connect()},e)}handleMessage(e){e.type&&this.emit(e.type,e.data),this.emit("message",e)}send(e,n={}){return this.ws&&this.ws.readyState===WebSocket.OPEN?(this.ws.send(JSON.stringify({type:e,data:n})),!0):!1}on(e,n){this.messageHandlers.has(e)||this.messageHandlers.set(e,[]),this.messageHandlers.get(e).push(n)}off(e,n){const i=this.messageHandlers.get(e);if(i){const s=i.indexOf(n);s>-1&&i.splice(s,1)}}emit(e,n){const i=this.messageHandlers.get(e);i&&i.forEach(s=>s(n))}disconnect(){this.intentionallyClosed=!0,this.reconnectTimer&&(clearTimeout(this.reconnectTimer),this.reconnectTimer=null),this.reconnectAttempts=0,this.ws&&(this.ws.onopen=null,this.ws.onclose=null,this.ws.onerror=null,this.ws.onmessage=null,(this.ws.readyState===WebSocket.OPEN||this.ws.readyState===WebSocket.CONNECTING)&&this.ws.close(),this.ws=null),this.connected.value=!1}clearHandlers(){this.messageHandlers.clear()}}const Nt=new l0;/*!
 * vue-router v4.6.4
 * (c) 2025 Eduardo San Martin Morote
 * @license MIT
 */const tr=typeof document<"u";function nm(t){return typeof t=="object"||"displayName"in t||"props"in t||"__vccOpts"in t}function c0(t){return t.__esModule||t[Symbol.toStringTag]==="Module"||t.default&&nm(t.default)}const Mt=Object.assign;function hl(t,e){const n={};for(const i in e){const s=e[i];n[i]=Wn(s)?s.map(t):t(s)}return n}const Qr=()=>{},Wn=Array.isArray;function sf(t,e){const n={};for(const i in t)n[i]=i in e?e[i]:t[i];return n}const im=/#/g,u0=/&/g,d0=/\//g,f0=/=/g,h0=/\?/g,sm=/\+/g,p0=/%5B/g,m0=/%5D/g,rm=/%5E/g,g0=/%60/g,om=/%7B/g,_0=/%7C/g,am=/%7D/g,v0=/%20/g;function Iu(t){return t==null?"":encodeURI(""+t).replace(_0,"|").replace(p0,"[").replace(m0,"]")}function x0(t){return Iu(t).replace(om,"{").replace(am,"}").replace(rm,"^")}function mc(t){return Iu(t).replace(sm,"%2B").replace(v0,"+").replace(im,"%23").replace(u0,"%26").replace(g0,"`").replace(om,"{").replace(am,"}").replace(rm,"^")}function S0(t){return mc(t).replace(f0,"%3D")}function M0(t){return Iu(t).replace(im,"%23").replace(h0,"%3F")}function y0(t){return M0(t).replace(d0,"%2F")}function fo(t){if(t==null)return null;try{return decodeURIComponent(""+t)}catch{}return""+t}const b0=/\/$/,E0=t=>t.replace(b0,"");function pl(t,e,n="/"){let i,s={},r="",o="";const a=e.indexOf("#");let l=e.indexOf("?");return l=a>=0&&l>a?-1:l,l>=0&&(i=e.slice(0,l),r=e.slice(l,a>0?a:e.length),s=t(r.slice(1))),a>=0&&(i=i||e.slice(0,a),o=e.slice(a,e.length)),i=C0(i??e,n),{fullPath:i+r+o,path:i,query:s,hash:fo(o)}}function T0(t,e){const n=e.query?t(e.query):"";return e.path+(n&&"?")+n+(e.hash||"")}function rf(t,e){return!e||!t.toLowerCase().startsWith(e.toLowerCase())?t:t.slice(e.length)||"/"}function A0(t,e,n){const i=e.matched.length-1,s=n.matched.length-1;return i>-1&&i===s&&gr(e.matched[i],n.matched[s])&&lm(e.params,n.params)&&t(e.query)===t(n.query)&&e.hash===n.hash}function gr(t,e){return(t.aliasOf||t)===(e.aliasOf||e)}function lm(t,e){if(Object.keys(t).length!==Object.keys(e).length)return!1;for(var n in t)if(!w0(t[n],e[n]))return!1;return!0}function w0(t,e){return Wn(t)?of(t,e):Wn(e)?of(e,t):(t==null?void 0:t.valueOf())===(e==null?void 0:e.valueOf())}function of(t,e){return Wn(e)?t.length===e.length&&t.every((n,i)=>n===e[i]):t.length===1&&t[0]===e}function C0(t,e){if(t.startsWith("/"))return t;if(!t)return e;const n=e.split("/"),i=t.split("/"),s=i[i.length-1];(s===".."||s===".")&&i.push("");let r=n.length-1,o,a;for(o=0;o<i.length;o++)if(a=i[o],a!==".")if(a==="..")r>1&&r--;else break;return n.slice(0,r).join("/")+"/"+i.slice(o).join("/")}const Wi={path:"/",name:void 0,params:{},query:{},hash:"",fullPath:"/",matched:[],meta:{},redirectedFrom:void 0};let gc=function(t){return t.pop="pop",t.push="push",t}({}),ml=function(t){return t.back="back",t.forward="forward",t.unknown="",t}({});function R0(t){if(!t)if(tr){const e=document.querySelector("base");t=e&&e.getAttribute("href")||"/",t=t.replace(/^\w+:\/\/[^\/]+/,"")}else t="/";return t[0]!=="/"&&t[0]!=="#"&&(t="/"+t),E0(t)}const P0=/^[^#]+#/;function I0(t,e){return t.replace(P0,"#")+e}function L0(t,e){const n=document.documentElement.getBoundingClientRect(),i=t.getBoundingClientRect();return{behavior:e.behavior,left:i.left-n.left-(e.left||0),top:i.top-n.top-(e.top||0)}}const Xa=()=>({left:window.scrollX,top:window.scrollY});function D0(t){let e;if("el"in t){const n=t.el,i=typeof n=="string"&&n.startsWith("#"),s=typeof n=="string"?i?document.getElementById(n.slice(1)):document.querySelector(n):n;if(!s)return;e=L0(s,t)}else e=t;"scrollBehavior"in document.documentElement.style?window.scrollTo(e):window.scrollTo(e.left!=null?e.left:window.scrollX,e.top!=null?e.top:window.scrollY)}function af(t,e){return(history.state?history.state.position-e:-1)+t}const _c=new Map;function N0(t,e){_c.set(t,e)}function U0(t){const e=_c.get(t);return _c.delete(t),e}function F0(t){return typeof t=="string"||t&&typeof t=="object"}function cm(t){return typeof t=="string"||typeof t=="symbol"}let Ot=function(t){return t[t.MATCHER_NOT_FOUND=1]="MATCHER_NOT_FOUND",t[t.NAVIGATION_GUARD_REDIRECT=2]="NAVIGATION_GUARD_REDIRECT",t[t.NAVIGATION_ABORTED=4]="NAVIGATION_ABORTED",t[t.NAVIGATION_CANCELLED=8]="NAVIGATION_CANCELLED",t[t.NAVIGATION_DUPLICATED=16]="NAVIGATION_DUPLICATED",t}({});const um=Symbol("");Ot.MATCHER_NOT_FOUND+"",Ot.NAVIGATION_GUARD_REDIRECT+"",Ot.NAVIGATION_ABORTED+"",Ot.NAVIGATION_CANCELLED+"",Ot.NAVIGATION_DUPLICATED+"";function _r(t,e){return Mt(new Error,{type:t,[um]:!0},e)}function mi(t,e){return t instanceof Error&&um in t&&(e==null||!!(t.type&e))}const O0=["params","query","hash"];function B0(t){if(typeof t=="string")return t;if(t.path!=null)return t.path;const e={};for(const n of O0)n in t&&(e[n]=t[n]);return JSON.stringify(e,null,2)}function k0(t){const e={};if(t===""||t==="?")return e;const n=(t[0]==="?"?t.slice(1):t).split("&");for(let i=0;i<n.length;++i){const s=n[i].replace(sm," "),r=s.indexOf("="),o=fo(r<0?s:s.slice(0,r)),a=r<0?null:fo(s.slice(r+1));if(o in e){let l=e[o];Wn(l)||(l=e[o]=[l]),l.push(a)}else e[o]=a}return e}function lf(t){let e="";for(let n in t){const i=t[n];if(n=S0(n),i==null){i!==void 0&&(e+=(e.length?"&":"")+n);continue}(Wn(i)?i.map(s=>s&&mc(s)):[i&&mc(i)]).forEach(s=>{s!==void 0&&(e+=(e.length?"&":"")+n,s!=null&&(e+="="+s))})}return e}function V0(t){const e={};for(const n in t){const i=t[n];i!==void 0&&(e[n]=Wn(i)?i.map(s=>s==null?null:""+s):i==null?i:""+i)}return e}const z0=Symbol(""),cf=Symbol(""),Lu=Symbol(""),dm=Symbol(""),vc=Symbol("");function Lr(){let t=[];function e(i){return t.push(i),()=>{const s=t.indexOf(i);s>-1&&t.splice(s,1)}}function n(){t=[]}return{add:e,list:()=>t.slice(),reset:n}}function ts(t,e,n,i,s,r=o=>o()){const o=i&&(i.enterCallbacks[s]=i.enterCallbacks[s]||[]);return()=>new Promise((a,l)=>{const c=d=>{d===!1?l(_r(Ot.NAVIGATION_ABORTED,{from:n,to:e})):d instanceof Error?l(d):F0(d)?l(_r(Ot.NAVIGATION_GUARD_REDIRECT,{from:e,to:d})):(o&&i.enterCallbacks[s]===o&&typeof d=="function"&&o.push(d),a())},u=r(()=>t.call(i&&i.instances[s],e,n,c));let f=Promise.resolve(u);t.length<3&&(f=f.then(c)),f.catch(d=>l(d))})}function gl(t,e,n,i,s=r=>r()){const r=[];for(const o of t)for(const a in o.components){let l=o.components[a];if(!(e!=="beforeRouteEnter"&&!o.instances[a]))if(nm(l)){const c=(l.__vccOpts||l)[e];c&&r.push(ts(c,n,i,o,a,s))}else{let c=l();r.push(()=>c.then(u=>{if(!u)throw new Error(`Couldn't resolve component "${a}" at "${o.path}"`);const f=c0(u)?u.default:u;o.mods[a]=u,o.components[a]=f;const d=(f.__vccOpts||f)[e];return d&&ts(d,n,i,o,a,s)()}))}}return r}function G0(t,e){const n=[],i=[],s=[],r=Math.max(e.matched.length,t.matched.length);for(let o=0;o<r;o++){const a=e.matched[o];a&&(t.matched.find(c=>gr(c,a))?i.push(a):n.push(a));const l=t.matched[o];l&&(e.matched.find(c=>gr(c,l))||s.push(l))}return[n,i,s]}/*!
 * vue-router v4.6.4
 * (c) 2025 Eduardo San Martin Morote
 * @license MIT
 */let H0=()=>location.protocol+"//"+location.host;function fm(t,e){const{pathname:n,search:i,hash:s}=e,r=t.indexOf("#");if(r>-1){let o=s.includes(t.slice(r))?t.slice(r).length:1,a=s.slice(o);return a[0]!=="/"&&(a="/"+a),rf(a,"")}return rf(n,t)+i+s}function W0(t,e,n,i){let s=[],r=[],o=null;const a=({state:d})=>{const p=fm(t,location),g=n.value,M=e.value;let _=0;if(d){if(n.value=p,e.value=d,o&&o===g){o=null;return}_=M?d.position-M.position:0}else i(p);s.forEach(m=>{m(n.value,g,{delta:_,type:gc.pop,direction:_?_>0?ml.forward:ml.back:ml.unknown})})};function l(){o=n.value}function c(d){s.push(d);const p=()=>{const g=s.indexOf(d);g>-1&&s.splice(g,1)};return r.push(p),p}function u(){if(document.visibilityState==="hidden"){const{history:d}=window;if(!d.state)return;d.replaceState(Mt({},d.state,{scroll:Xa()}),"")}}function f(){for(const d of r)d();r=[],window.removeEventListener("popstate",a),window.removeEventListener("pagehide",u),document.removeEventListener("visibilitychange",u)}return window.addEventListener("popstate",a),window.addEventListener("pagehide",u),document.addEventListener("visibilitychange",u),{pauseListeners:l,listen:c,destroy:f}}function uf(t,e,n,i=!1,s=!1){return{back:t,current:e,forward:n,replaced:i,position:window.history.length,scroll:s?Xa():null}}function $0(t){const{history:e,location:n}=window,i={value:fm(t,n)},s={value:e.state};s.value||r(i.value,{back:null,current:i.value,forward:null,position:e.length-1,replaced:!0,scroll:null},!0);function r(l,c,u){const f=t.indexOf("#"),d=f>-1?(n.host&&document.querySelector("base")?t:t.slice(f))+l:H0()+t+l;try{e[u?"replaceState":"pushState"](c,"",d),s.value=c}catch(p){console.error(p),n[u?"replace":"assign"](d)}}function o(l,c){r(l,Mt({},e.state,uf(s.value.back,l,s.value.forward,!0),c,{position:s.value.position}),!0),i.value=l}function a(l,c){const u=Mt({},s.value,e.state,{forward:l,scroll:Xa()});r(u.current,u,!0),r(l,Mt({},uf(i.value,l,null),{position:u.position+1},c),!1),i.value=l}return{location:i,state:s,push:a,replace:o}}function X0(t){t=R0(t);const e=$0(t),n=W0(t,e.state,e.location,e.replace);function i(r,o=!0){o||n.pauseListeners(),history.go(r)}const s=Mt({location:"",base:t,go:i,createHref:I0.bind(null,t)},e,n);return Object.defineProperty(s,"location",{enumerable:!0,get:()=>e.location.value}),Object.defineProperty(s,"state",{enumerable:!0,get:()=>e.state.value}),s}let Ts=function(t){return t[t.Static=0]="Static",t[t.Param=1]="Param",t[t.Group=2]="Group",t}({});var qt=function(t){return t[t.Static=0]="Static",t[t.Param=1]="Param",t[t.ParamRegExp=2]="ParamRegExp",t[t.ParamRegExpEnd=3]="ParamRegExpEnd",t[t.EscapeNext=4]="EscapeNext",t}(qt||{});const q0={type:Ts.Static,value:""},Y0=/[a-zA-Z0-9_]/;function j0(t){if(!t)return[[]];if(t==="/")return[[q0]];if(!t.startsWith("/"))throw new Error(`Invalid path "${t}"`);function e(p){throw new Error(`ERR (${n})/"${c}": ${p}`)}let n=qt.Static,i=n;const s=[];let r;function o(){r&&s.push(r),r=[]}let a=0,l,c="",u="";function f(){c&&(n===qt.Static?r.push({type:Ts.Static,value:c}):n===qt.Param||n===qt.ParamRegExp||n===qt.ParamRegExpEnd?(r.length>1&&(l==="*"||l==="+")&&e(`A repeatable param (${c}) must be alone in its segment. eg: '/:ids+.`),r.push({type:Ts.Param,value:c,regexp:u,repeatable:l==="*"||l==="+",optional:l==="*"||l==="?"})):e("Invalid state to consume buffer"),c="")}function d(){c+=l}for(;a<t.length;){if(l=t[a++],l==="\\"&&n!==qt.ParamRegExp){i=n,n=qt.EscapeNext;continue}switch(n){case qt.Static:l==="/"?(c&&f(),o()):l===":"?(f(),n=qt.Param):d();break;case qt.EscapeNext:d(),n=i;break;case qt.Param:l==="("?n=qt.ParamRegExp:Y0.test(l)?d():(f(),n=qt.Static,l!=="*"&&l!=="?"&&l!=="+"&&a--);break;case qt.ParamRegExp:l===")"?u[u.length-1]=="\\"?u=u.slice(0,-1)+l:n=qt.ParamRegExpEnd:u+=l;break;case qt.ParamRegExpEnd:f(),n=qt.Static,l!=="*"&&l!=="?"&&l!=="+"&&a--,u="";break;default:e("Unknown state");break}}return n===qt.ParamRegExp&&e(`Unfinished custom RegExp for param "${c}"`),f(),o(),s}const df="[^/]+?",K0={sensitive:!1,strict:!1,start:!0,end:!0};var pn=function(t){return t[t._multiplier=10]="_multiplier",t[t.Root=90]="Root",t[t.Segment=40]="Segment",t[t.SubSegment=30]="SubSegment",t[t.Static=40]="Static",t[t.Dynamic=20]="Dynamic",t[t.BonusCustomRegExp=10]="BonusCustomRegExp",t[t.BonusWildcard=-50]="BonusWildcard",t[t.BonusRepeatable=-20]="BonusRepeatable",t[t.BonusOptional=-8]="BonusOptional",t[t.BonusStrict=.7000000000000001]="BonusStrict",t[t.BonusCaseSensitive=.25]="BonusCaseSensitive",t}(pn||{});const Z0=/[.+*?^${}()[\]/\\]/g;function J0(t,e){const n=Mt({},K0,e),i=[];let s=n.start?"^":"";const r=[];for(const c of t){const u=c.length?[]:[pn.Root];n.strict&&!c.length&&(s+="/");for(let f=0;f<c.length;f++){const d=c[f];let p=pn.Segment+(n.sensitive?pn.BonusCaseSensitive:0);if(d.type===Ts.Static)f||(s+="/"),s+=d.value.replace(Z0,"\\$&"),p+=pn.Static;else if(d.type===Ts.Param){const{value:g,repeatable:M,optional:_,regexp:m}=d;r.push({name:g,repeatable:M,optional:_});const v=m||df;if(v!==df){p+=pn.BonusCustomRegExp;try{`${v}`}catch(b){throw new Error(`Invalid custom RegExp for param "${g}" (${v}): `+b.message)}}let w=M?`((?:${v})(?:/(?:${v}))*)`:`(${v})`;f||(w=_&&c.length<2?`(?:/${w})`:"/"+w),_&&(w+="?"),s+=w,p+=pn.Dynamic,_&&(p+=pn.BonusOptional),M&&(p+=pn.BonusRepeatable),v===".*"&&(p+=pn.BonusWildcard)}u.push(p)}i.push(u)}if(n.strict&&n.end){const c=i.length-1;i[c][i[c].length-1]+=pn.BonusStrict}n.strict||(s+="/?"),n.end?s+="$":n.strict&&!s.endsWith("/")&&(s+="(?:/|$)");const o=new RegExp(s,n.sensitive?"":"i");function a(c){const u=c.match(o),f={};if(!u)return null;for(let d=1;d<u.length;d++){const p=u[d]||"",g=r[d-1];f[g.name]=p&&g.repeatable?p.split("/"):p}return f}function l(c){let u="",f=!1;for(const d of t){(!f||!u.endsWith("/"))&&(u+="/"),f=!1;for(const p of d)if(p.type===Ts.Static)u+=p.value;else if(p.type===Ts.Param){const{value:g,repeatable:M,optional:_}=p,m=g in c?c[g]:"";if(Wn(m)&&!M)throw new Error(`Provided param "${g}" is an array but it is not repeatable (* or + modifiers)`);const v=Wn(m)?m.join("/"):m;if(!v)if(_)d.length<2&&(u.endsWith("/")?u=u.slice(0,-1):f=!0);else throw new Error(`Missing required param "${g}"`);u+=v}}return u||"/"}return{re:o,score:i,keys:r,parse:a,stringify:l}}function Q0(t,e){let n=0;for(;n<t.length&&n<e.length;){const i=e[n]-t[n];if(i)return i;n++}return t.length<e.length?t.length===1&&t[0]===pn.Static+pn.Segment?-1:1:t.length>e.length?e.length===1&&e[0]===pn.Static+pn.Segment?1:-1:0}function hm(t,e){let n=0;const i=t.score,s=e.score;for(;n<i.length&&n<s.length;){const r=Q0(i[n],s[n]);if(r)return r;n++}if(Math.abs(s.length-i.length)===1){if(ff(i))return 1;if(ff(s))return-1}return s.length-i.length}function ff(t){const e=t[t.length-1];return t.length>0&&e[e.length-1]<0}const ex={strict:!1,end:!0,sensitive:!1};function tx(t,e,n){const i=J0(j0(t.path),n),s=Mt(i,{record:t,parent:e,children:[],alias:[]});return e&&!s.record.aliasOf==!e.record.aliasOf&&e.children.push(s),s}function nx(t,e){const n=[],i=new Map;e=sf(ex,e);function s(f){return i.get(f)}function r(f,d,p){const g=!p,M=pf(f);M.aliasOf=p&&p.record;const _=sf(e,f),m=[M];if("alias"in f){const b=typeof f.alias=="string"?[f.alias]:f.alias;for(const L of b)m.push(pf(Mt({},M,{components:p?p.record.components:M.components,path:L,aliasOf:p?p.record:M})))}let v,w;for(const b of m){const{path:L}=b;if(d&&L[0]!=="/"){const C=d.record.path,T=C[C.length-1]==="/"?"":"/";b.path=d.record.path+(L&&T+L)}if(v=tx(b,d,_),p?p.alias.push(v):(w=w||v,w!==v&&w.alias.push(v),g&&f.name&&!mf(v)&&o(f.name)),pm(v)&&l(v),M.children){const C=M.children;for(let T=0;T<C.length;T++)r(C[T],v,p&&p.children[T])}p=p||v}return w?()=>{o(w)}:Qr}function o(f){if(cm(f)){const d=i.get(f);d&&(i.delete(f),n.splice(n.indexOf(d),1),d.children.forEach(o),d.alias.forEach(o))}else{const d=n.indexOf(f);d>-1&&(n.splice(d,1),f.record.name&&i.delete(f.record.name),f.children.forEach(o),f.alias.forEach(o))}}function a(){return n}function l(f){const d=rx(f,n);n.splice(d,0,f),f.record.name&&!mf(f)&&i.set(f.record.name,f)}function c(f,d){let p,g={},M,_;if("name"in f&&f.name){if(p=i.get(f.name),!p)throw _r(Ot.MATCHER_NOT_FOUND,{location:f});_=p.record.name,g=Mt(hf(d.params,p.keys.filter(w=>!w.optional).concat(p.parent?p.parent.keys.filter(w=>w.optional):[]).map(w=>w.name)),f.params&&hf(f.params,p.keys.map(w=>w.name))),M=p.stringify(g)}else if(f.path!=null)M=f.path,p=n.find(w=>w.re.test(M)),p&&(g=p.parse(M),_=p.record.name);else{if(p=d.name?i.get(d.name):n.find(w=>w.re.test(d.path)),!p)throw _r(Ot.MATCHER_NOT_FOUND,{location:f,currentLocation:d});_=p.record.name,g=Mt({},d.params,f.params),M=p.stringify(g)}const m=[];let v=p;for(;v;)m.unshift(v.record),v=v.parent;return{name:_,path:M,params:g,matched:m,meta:sx(m)}}t.forEach(f=>r(f));function u(){n.length=0,i.clear()}return{addRoute:r,resolve:c,removeRoute:o,clearRoutes:u,getRoutes:a,getRecordMatcher:s}}function hf(t,e){const n={};for(const i of e)i in t&&(n[i]=t[i]);return n}function pf(t){const e={path:t.path,redirect:t.redirect,name:t.name,meta:t.meta||{},aliasOf:t.aliasOf,beforeEnter:t.beforeEnter,props:ix(t),children:t.children||[],instances:{},leaveGuards:new Set,updateGuards:new Set,enterCallbacks:{},components:"components"in t?t.components||null:t.component&&{default:t.component}};return Object.defineProperty(e,"mods",{value:{}}),e}function ix(t){const e={},n=t.props||!1;if("component"in t)e.default=n;else for(const i in t.components)e[i]=typeof n=="object"?n[i]:n;return e}function mf(t){for(;t;){if(t.record.aliasOf)return!0;t=t.parent}return!1}function sx(t){return t.reduce((e,n)=>Mt(e,n.meta),{})}function rx(t,e){let n=0,i=e.length;for(;n!==i;){const r=n+i>>1;hm(t,e[r])<0?i=r:n=r+1}const s=ox(t);return s&&(i=e.lastIndexOf(s,i-1)),i}function ox(t){let e=t;for(;e=e.parent;)if(pm(e)&&hm(t,e)===0)return e}function pm({record:t}){return!!(t.name||t.components&&Object.keys(t.components).length||t.redirect)}function gf(t){const e=ai(Lu),n=ai(dm),i=Xe(()=>{const l=B(t.to);return e.resolve(l)}),s=Xe(()=>{const{matched:l}=i.value,{length:c}=l,u=l[c-1],f=n.matched;if(!u||!f.length)return-1;const d=f.findIndex(gr.bind(null,u));if(d>-1)return d;const p=_f(l[c-2]);return c>1&&_f(u)===p&&f[f.length-1].path!==p?f.findIndex(gr.bind(null,l[c-2])):d}),r=Xe(()=>s.value>-1&&dx(n.params,i.value.params)),o=Xe(()=>s.value>-1&&s.value===n.matched.length-1&&lm(n.params,i.value.params));function a(l={}){if(ux(l)){const c=e[B(t.replace)?"replace":"push"](B(t.to)).catch(Qr);return t.viewTransition&&typeof document<"u"&&"startViewTransition"in document&&document.startViewTransition(()=>c),c}return Promise.resolve()}return{route:i,href:Xe(()=>i.value.href),isActive:r,isExactActive:o,navigate:a}}function ax(t){return t.length===1?t[0]:t}const lx=Sn({name:"RouterLink",compatConfig:{MODE:3},props:{to:{type:[String,Object],required:!0},replace:Boolean,activeClass:String,exactActiveClass:String,custom:Boolean,ariaCurrentValue:{type:String,default:"page"},viewTransition:Boolean},useLink:gf,setup(t,{slots:e}){const n=xo(gf(t)),{options:i}=ai(Lu),s=Xe(()=>({[vf(t.activeClass,i.linkActiveClass,"router-link-active")]:n.isActive,[vf(t.exactActiveClass,i.linkExactActiveClass,"router-link-exact-active")]:n.isExactActive}));return()=>{const r=e.default&&ax(e.default(n));return t.custom?r:Ru("a",{"aria-current":n.isExactActive?t.ariaCurrentValue:null,href:n.href,onClick:n.navigate,class:s.value},r)}}}),cx=lx;function ux(t){if(!(t.metaKey||t.altKey||t.ctrlKey||t.shiftKey)&&!t.defaultPrevented&&!(t.button!==void 0&&t.button!==0)){if(t.currentTarget&&t.currentTarget.getAttribute){const e=t.currentTarget.getAttribute("target");if(/\b_blank\b/i.test(e))return}return t.preventDefault&&t.preventDefault(),!0}}function dx(t,e){for(const n in e){const i=e[n],s=t[n];if(typeof i=="string"){if(i!==s)return!1}else if(!Wn(s)||s.length!==i.length||i.some((r,o)=>r.valueOf()!==s[o].valueOf()))return!1}return!0}function _f(t){return t?t.aliasOf?t.aliasOf.path:t.path:""}const vf=(t,e,n)=>t??e??n,fx=Sn({name:"RouterView",inheritAttrs:!1,props:{name:{type:String,default:"default"},route:Object},compatConfig:{MODE:3},setup(t,{attrs:e,slots:n}){const i=ai(vc),s=Xe(()=>t.route||i.value),r=ai(cf,0),o=Xe(()=>{let c=B(r);const{matched:u}=s.value;let f;for(;(f=u[c])&&!f.components;)c++;return c}),a=Xe(()=>s.value.matched[o.value]);ea(cf,Xe(()=>o.value+1)),ea(z0,a),ea(vc,s);const l=Ie();return zn(()=>[l.value,a.value,t.name],([c,u,f],[d,p,g])=>{u&&(u.instances[f]=c,p&&p!==u&&c&&c===d&&(u.leaveGuards.size||(u.leaveGuards=p.leaveGuards),u.updateGuards.size||(u.updateGuards=p.updateGuards))),c&&u&&(!p||!gr(u,p)||!d)&&(u.enterCallbacks[f]||[]).forEach(M=>M(c))},{flush:"post"}),()=>{const c=s.value,u=t.name,f=a.value,d=f&&f.components[u];if(!d)return xf(n.default,{Component:d,route:c});const p=f.props[u],g=p?p===!0?c.params:typeof p=="function"?p(c):p:null,_=Ru(d,Mt({},g,e,{onVnodeUnmounted:m=>{m.component.isUnmounted&&(f.instances[u]=null)},ref:l}));return xf(n.default,{Component:_,route:c})||_}}});function xf(t,e){if(!t)return null;const n=t(e);return n.length===1?n[0]:n}const hx=fx;function px(t){const e=nx(t.routes,t),n=t.parseQuery||k0,i=t.stringifyQuery||lf,s=t.history,r=Lr(),o=Lr(),a=Lr(),l=kg(Wi);let c=Wi;tr&&t.scrollBehavior&&"scrollRestoration"in history&&(history.scrollRestoration="manual");const u=hl.bind(null,N=>""+N),f=hl.bind(null,y0),d=hl.bind(null,fo);function p(N,z){let Q,xe;return cm(N)?(Q=e.getRecordMatcher(N),xe=z):xe=N,e.addRoute(xe,Q)}function g(N){const z=e.getRecordMatcher(N);z&&e.removeRoute(z)}function M(){return e.getRoutes().map(N=>N.record)}function _(N){return!!e.getRecordMatcher(N)}function m(N,z){if(z=Mt({},z||l.value),typeof N=="string"){const O=pl(n,N,z.path),J=e.resolve({path:O.path},z),ue=s.createHref(O.fullPath);return Mt(O,J,{params:d(J.params),hash:fo(O.hash),redirectedFrom:void 0,href:ue})}let Q;if(N.path!=null)Q=Mt({},N,{path:pl(n,N.path,z.path).path});else{const O=Mt({},N.params);for(const J in O)O[J]==null&&delete O[J];Q=Mt({},N,{params:f(O)}),z.params=f(z.params)}const xe=e.resolve(Q,z),be=N.hash||"";xe.params=u(d(xe.params));const Je=T0(i,Mt({},N,{hash:x0(be),path:xe.path})),P=s.createHref(Je);return Mt({fullPath:Je,hash:be,query:i===lf?V0(N.query):N.query||{}},xe,{redirectedFrom:void 0,href:P})}function v(N){return typeof N=="string"?pl(n,N,l.value.path):Mt({},N)}function w(N,z){if(c!==N)return _r(Ot.NAVIGATION_CANCELLED,{from:z,to:N})}function b(N){return T(N)}function L(N){return b(Mt(v(N),{replace:!0}))}function C(N,z){const Q=N.matched[N.matched.length-1];if(Q&&Q.redirect){const{redirect:xe}=Q;let be=typeof xe=="function"?xe(N,z):xe;return typeof be=="string"&&(be=be.includes("?")||be.includes("#")?be=v(be):{path:be},be.params={}),Mt({query:N.query,hash:N.hash,params:be.path!=null?{}:N.params},be)}}function T(N,z){const Q=c=m(N),xe=l.value,be=N.state,Je=N.force,P=N.replace===!0,O=C(Q,xe);if(O)return T(Mt(v(O),{state:typeof O=="object"?Mt({},be,O.state):be,force:Je,replace:P}),z||Q);const J=Q;J.redirectedFrom=z;let ue;return!Je&&A0(i,xe,Q)&&(ue=_r(Ot.NAVIGATION_DUPLICATED,{to:J,from:xe}),Me(xe,xe,!0,!1)),(ue?Promise.resolve(ue):V(J,xe)).catch(fe=>mi(fe)?mi(fe,Ot.NAVIGATION_GUARD_REDIRECT)?fe:re(fe):I(fe,J,xe)).then(fe=>{if(fe){if(mi(fe,Ot.NAVIGATION_GUARD_REDIRECT))return T(Mt({replace:P},v(fe.to),{state:typeof fe.to=="object"?Mt({},be,fe.to.state):be,force:Je}),z||J)}else fe=F(J,xe,!0,P,be);return D(J,xe,fe),fe})}function x(N,z){const Q=w(N,z);return Q?Promise.reject(Q):Promise.resolve()}function E(N){const z=rt.values().next().value;return z&&typeof z.runWithContext=="function"?z.runWithContext(N):N()}function V(N,z){let Q;const[xe,be,Je]=G0(N,z);Q=gl(xe.reverse(),"beforeRouteLeave",N,z);for(const O of xe)O.leaveGuards.forEach(J=>{Q.push(ts(J,N,z))});const P=x.bind(null,N,z);return Q.push(P),H(Q).then(()=>{Q=[];for(const O of r.list())Q.push(ts(O,N,z));return Q.push(P),H(Q)}).then(()=>{Q=gl(be,"beforeRouteUpdate",N,z);for(const O of be)O.updateGuards.forEach(J=>{Q.push(ts(J,N,z))});return Q.push(P),H(Q)}).then(()=>{Q=[];for(const O of Je)if(O.beforeEnter)if(Wn(O.beforeEnter))for(const J of O.beforeEnter)Q.push(ts(J,N,z));else Q.push(ts(O.beforeEnter,N,z));return Q.push(P),H(Q)}).then(()=>(N.matched.forEach(O=>O.enterCallbacks={}),Q=gl(Je,"beforeRouteEnter",N,z,E),Q.push(P),H(Q))).then(()=>{Q=[];for(const O of o.list())Q.push(ts(O,N,z));return Q.push(P),H(Q)}).catch(O=>mi(O,Ot.NAVIGATION_CANCELLED)?O:Promise.reject(O))}function D(N,z,Q){a.list().forEach(xe=>E(()=>xe(N,z,Q)))}function F(N,z,Q,xe,be){const Je=w(N,z);if(Je)return Je;const P=z===Wi,O=tr?history.state:{};Q&&(xe||P?s.replace(N.fullPath,Mt({scroll:P&&O&&O.scroll},be)):s.push(N.fullPath,be)),l.value=N,Me(N,z,Q,P),re()}let Z;function ee(){Z||(Z=s.listen((N,z,Q)=>{if(!Ke.listening)return;const xe=m(N),be=C(xe,Ke.currentRoute.value);if(be){T(Mt(be,{replace:!0,force:!0}),xe).catch(Qr);return}c=xe;const Je=l.value;tr&&N0(af(Je.fullPath,Q.delta),Xa()),V(xe,Je).catch(P=>mi(P,Ot.NAVIGATION_ABORTED|Ot.NAVIGATION_CANCELLED)?P:mi(P,Ot.NAVIGATION_GUARD_REDIRECT)?(T(Mt(v(P.to),{force:!0}),xe).then(O=>{mi(O,Ot.NAVIGATION_ABORTED|Ot.NAVIGATION_DUPLICATED)&&!Q.delta&&Q.type===gc.pop&&s.go(-1,!1)}).catch(Qr),Promise.reject()):(Q.delta&&s.go(-Q.delta,!1),I(P,xe,Je))).then(P=>{P=P||F(xe,Je,!1),P&&(Q.delta&&!mi(P,Ot.NAVIGATION_CANCELLED)?s.go(-Q.delta,!1):Q.type===gc.pop&&mi(P,Ot.NAVIGATION_ABORTED|Ot.NAVIGATION_DUPLICATED)&&s.go(-1,!1)),D(xe,Je,P)}).catch(Qr)}))}let G=Lr(),q=Lr(),k;function I(N,z,Q){re(N);const xe=q.list();return xe.length?xe.forEach(be=>be(N,z,Q)):console.error(N),Promise.reject(N)}function R(){return k&&l.value!==Wi?Promise.resolve():new Promise((N,z)=>{G.add([N,z])})}function re(N){return k||(k=!N,ee(),G.list().forEach(([z,Q])=>N?Q(N):z()),G.reset()),N}function Me(N,z,Q,xe){const{scrollBehavior:be}=t;if(!tr||!be)return Promise.resolve();const Je=!Q&&U0(af(N.fullPath,0))||(xe||!Q)&&history.state&&history.state.scroll||null;return Ps().then(()=>be(N,z,Je)).then(P=>P&&D0(P)).catch(P=>I(P,N,z))}const he=N=>s.go(N);let He;const rt=new Set,Ke={currentRoute:l,listening:!0,addRoute:p,removeRoute:g,clearRoutes:e.clearRoutes,hasRoute:_,getRoutes:M,resolve:m,options:t,push:b,replace:L,go:he,back:()=>he(-1),forward:()=>he(1),beforeEach:r.add,beforeResolve:o.add,afterEach:a.add,onError:q.add,isReady:R,install(N){N.component("RouterLink",cx),N.component("RouterView",hx),N.config.globalProperties.$router=Ke,Object.defineProperty(N.config.globalProperties,"$route",{enumerable:!0,get:()=>B(l)}),tr&&!He&&l.value===Wi&&(He=!0,b(s.location).catch(xe=>{}));const z={};for(const xe in Wi)Object.defineProperty(z,xe,{get:()=>l.value[xe],enumerable:!0});N.provide(Lu,Ke),N.provide(dm,Kh(z)),N.provide(vc,l);const Q=N.unmount;rt.add(N),N.unmount=function(){rt.delete(N),rt.size<1&&(c=Wi,Z&&Z(),Z=null,l.value=Wi,He=!1,k=!1),Q()}}};function H(N){return N.reduce((z,Q)=>z.then(()=>E(Q)),Promise.resolve())}return Ke}const Mn=(t,e)=>{const n=t.__vccOpts||t;for(const[i,s]of e)n[i]=s;return n},mx={key:0,class:"card-header"},gx={class:"card-header-left"},_x={key:0,class:"card-title-section"},vx={key:0,class:"subtitle"},xx={key:0,class:"card-header-actions"},Sx={class:"card-body"},Mx={key:1,class:"card-footer"},yx={__name:"Card",props:{title:String,subtitle:String,noPadding:Boolean},setup(t){return(e,n)=>(X(),K("div",{class:Ge(["card",{"no-padding":t.noPadding}])},[e.$slots.header||t.title?(X(),K("div",mx,[h("div",gx,[t.title?(X(),K("div",_x,[h("h3",null,le(t.title),1),t.subtitle?(X(),K("p",vx,le(t.subtitle),1)):it("",!0)])):it("",!0),ir(e.$slots,"header",{},void 0,!0)]),e.$slots.actions?(X(),K("div",xx,[ir(e.$slots,"actions",{},void 0,!0)])):it("",!0)])):it("",!0),h("div",Sx,[ir(e.$slots,"default",{},void 0,!0)]),e.$slots.footer?(X(),K("div",Mx,[ir(e.$slots,"footer",{},void 0,!0)])):it("",!0)],2))}},_l=Mn(yx,[["__scopeId","data-v-d6961a31"]]),bx=["disabled"],Ex={key:0,class:"btn-spinner"},Tx={class:"btn-text"},Ax=Sn({__name:"Button",props:{variant:{type:String,default:"secondary",validator:t=>["primary","secondary","ghost","danger"].includes(t)},size:{type:String,default:"md",validator:t=>["sm","md","lg"].includes(t)},loading:Boolean,disabled:Boolean,block:Boolean},emits:["click"],setup(t){return(e,n)=>(X(),K("button",{class:Ge(["btn",[t.variant,t.size,{loading:t.loading,block:t.block}]]),disabled:t.disabled||t.loading,onClick:n[0]||(n[0]=i=>e.$emit("click",i))},[t.loading?(X(),K("span",Ex,[...n[1]||(n[1]=[h("svg",{viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"2"},[h("circle",{cx:"12",cy:"12",r:"10","stroke-dasharray":"60","stroke-dashoffset":"20"})],-1)])])):it("",!0),h("span",Tx,[ir(e.$slots,"default",{},void 0,!0)])],10,bx))}});const St=Mn(Ax,[["__scopeId","data-v-5ca115a3"]]),wx={key:0,class:"badge-dot"},Cx=Sn({__name:"Badge",props:{variant:{type:String,default:"default",validator:t=>["default","success","warning","danger","accent"].includes(t)},size:{type:String,default:"md",validator:t=>["sm","md","lg"].includes(t)},dot:Boolean},setup(t){return(e,n)=>(X(),K("span",{class:Ge(["badge",[t.variant,t.size]])},[t.dot?(X(),K("span",wx)):it("",!0),ir(e.$slots,"default",{},void 0,!0)],2))}});const ho=Mn(Cx,[["__scopeId","data-v-a0922c6c"]]),Rx={key:11,d:"m7 5 12 7-12 7V5Z"},Px={key:14,d:"m5 12 5 5 9-10"},Ix={key:22,d:"M2 7a2 2 0 0 1 2-2h5l2 2h9a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7Z"},Lx={key:24,d:"m6 9 6 6 6-6"},Dx={key:25,d:"m9 6 6 6-6 6"},Nx=Sn({__name:"Icon",props:{name:{type:String,default:"dashboard"},size:{type:String,default:"md",validator:t=>["sm","md","lg"].includes(t)}},setup(t){return(e,n)=>(X(),K("svg",{class:Ge(["icon",t.size]),viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"1.5","stroke-linecap":"round","stroke-linejoin":"round","aria-hidden":"true"},[t.name==="dashboard"?(X(),K(Ve,{key:0},[n[0]||(n[0]=h("rect",{x:"3",y:"3",width:"7",height:"7",rx:"1.5"},null,-1)),n[1]||(n[1]=h("rect",{x:"14",y:"3",width:"7",height:"7",rx:"1.5"},null,-1)),n[2]||(n[2]=h("rect",{x:"3",y:"14",width:"7",height:"7",rx:"1.5"},null,-1)),n[3]||(n[3]=h("rect",{x:"14",y:"14",width:"7",height:"7",rx:"1.5"},null,-1))],64)):t.name==="gimbal"?(X(),K(Ve,{key:1},[n[4]||(n[4]=cr('<circle cx="12" cy="12" r="3" data-v-2c933625></circle><path d="M12 2v2" data-v-2c933625></path><path d="M12 20v2" data-v-2c933625></path><path d="M2 12h2" data-v-2c933625></path><path d="M20 12h2" data-v-2c933625></path><path d="m5.6 5.6 1.4 1.4" data-v-2c933625></path><path d="m17 17 1.4 1.4" data-v-2c933625></path><path d="m18.4 5.6-1.4 1.4" data-v-2c933625></path><path d="m7 17-1.4 1.4" data-v-2c933625></path>',9))],64)):t.name==="lift"?(X(),K(Ve,{key:2},[n[5]||(n[5]=h("path",{d:"M12 3v18"},null,-1)),n[6]||(n[6]=h("path",{d:"m7 8 5-5 5 5"},null,-1)),n[7]||(n[7]=h("path",{d:"m7 16 5 5 5-5"},null,-1)),n[8]||(n[8]=h("path",{d:"M5 12h14"},null,-1))],64)):t.name==="chassis"?(X(),K(Ve,{key:3},[n[9]||(n[9]=h("rect",{x:"4",y:"12",width:"16",height:"5",rx:"2"},null,-1)),n[10]||(n[10]=h("circle",{cx:"7",cy:"17",r:"2"},null,-1)),n[11]||(n[11]=h("circle",{cx:"17",cy:"17",r:"2"},null,-1)),n[12]||(n[12]=h("path",{d:"M7 12V9a5 5 0 0 1 10 0v3"},null,-1))],64)):t.name==="sensors"?(X(),K(Ve,{key:4},[n[13]||(n[13]=h("path",{d:"M5.6 17a7 7 0 1 0 0-10"},null,-1)),n[14]||(n[14]=h("path",{d:"M8.6 14a3 3 0 1 0 0-4"},null,-1)),n[15]||(n[15]=h("path",{d:"M12 12v.01"},null,-1))],64)):t.name==="sequence"?(X(),K(Ve,{key:5},[n[16]||(n[16]=h("path",{d:"M4 6h8"},null,-1)),n[17]||(n[17]=h("path",{d:"M4 12h12"},null,-1)),n[18]||(n[18]=h("path",{d:"M4 18h8"},null,-1)),n[19]||(n[19]=h("path",{d:"m17 8 3 4-3 4"},null,-1))],64)):t.name==="logs"?(X(),K(Ve,{key:6},[n[20]||(n[20]=h("path",{d:"M8 3h7l5 5v13a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1Z"},null,-1)),n[21]||(n[21]=h("path",{d:"M15 3v5h5"},null,-1)),n[22]||(n[22]=h("path",{d:"M10 12h6"},null,-1)),n[23]||(n[23]=h("path",{d:"M10 16h6"},null,-1))],64)):t.name==="terminal"?(X(),K(Ve,{key:7},[n[24]||(n[24]=h("path",{d:"m5 7 5 5-5 5"},null,-1)),n[25]||(n[25]=h("path",{d:"M14 17h5"},null,-1))],64)):t.name==="stop"?(X(),K(Ve,{key:8},[n[26]||(n[26]=h("circle",{cx:"12",cy:"12",r:"9"},null,-1)),n[27]||(n[27]=h("rect",{x:"8",y:"8",width:"8",height:"8",rx:"2"},null,-1))],64)):t.name==="menu"?(X(),K(Ve,{key:9},[n[28]||(n[28]=h("path",{d:"M4 7h16"},null,-1)),n[29]||(n[29]=h("path",{d:"M4 12h16"},null,-1)),n[30]||(n[30]=h("path",{d:"M4 17h16"},null,-1))],64)):t.name==="close"?(X(),K(Ve,{key:10},[n[31]||(n[31]=h("path",{d:"m7 7 10 10"},null,-1)),n[32]||(n[32]=h("path",{d:"m17 7-10 10"},null,-1))],64)):t.name==="play"?(X(),K("path",Rx)):t.name==="pause"?(X(),K(Ve,{key:12},[n[33]||(n[33]=h("rect",{x:"6",y:"5",width:"4",height:"14",rx:"1"},null,-1)),n[34]||(n[34]=h("rect",{x:"14",y:"5",width:"4",height:"14",rx:"1"},null,-1))],64)):t.name==="plus"?(X(),K(Ve,{key:13},[n[35]||(n[35]=h("path",{d:"M12 5v14"},null,-1)),n[36]||(n[36]=h("path",{d:"M5 12h14"},null,-1))],64)):t.name==="check"?(X(),K("path",Px)):t.name==="battery"?(X(),K(Ve,{key:15},[n[37]||(n[37]=h("rect",{x:"2",y:"7",width:"16",height:"10",rx:"2"},null,-1)),n[38]||(n[38]=h("path",{d:"M22 9v6"},null,-1)),n[39]||(n[39]=h("rect",{x:"5",y:"10",width:"10",height:"4",rx:"1"},null,-1))],64)):t.name==="record"?(X(),K(Ve,{key:16},[n[40]||(n[40]=h("circle",{cx:"12",cy:"12",r:"9"},null,-1)),n[41]||(n[41]=h("circle",{cx:"12",cy:"12",r:"4"},null,-1))],64)):t.name==="alert"?(X(),K(Ve,{key:17},[n[42]||(n[42]=h("path",{d:"M12 3 2 21h20L12 3Z"},null,-1)),n[43]||(n[43]=h("path",{d:"M12 10v4"},null,-1)),n[44]||(n[44]=h("circle",{cx:"12",cy:"17",r:"0.5",fill:"currentColor"},null,-1))],64)):t.name==="home"?(X(),K(Ve,{key:18},[n[45]||(n[45]=h("path",{d:"m3 10 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V10Z"},null,-1)),n[46]||(n[46]=h("path",{d:"M9 21V12h6v9"},null,-1))],64)):t.name==="power"?(X(),K(Ve,{key:19},[n[47]||(n[47]=h("path",{d:"M12 2v8"},null,-1)),n[48]||(n[48]=h("circle",{cx:"12",cy:"16",r:"6"},null,-1))],64)):t.name==="vehicle"?(X(),K(Ve,{key:20},[n[49]||(n[49]=h("rect",{x:"2",y:"10",width:"20",height:"10",rx:"2"},null,-1)),n[50]||(n[50]=h("circle",{cx:"7",cy:"20",r:"2"},null,-1)),n[51]||(n[51]=h("circle",{cx:"17",cy:"20",r:"2"},null,-1)),n[52]||(n[52]=h("path",{d:"M5 10V7a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v3"},null,-1))],64)):t.name==="trash"?(X(),K(Ve,{key:21},[n[53]||(n[53]=cr('<path d="M4 6h16" data-v-2c933625></path><path d="M8 6V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2" data-v-2c933625></path><path d="M19 6v14a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V6" data-v-2c933625></path><path d="M10 10v6" data-v-2c933625></path><path d="M14 10v6" data-v-2c933625></path>',5))],64)):t.name==="folder"?(X(),K("path",Ix)):t.name==="clock"?(X(),K(Ve,{key:23},[n[54]||(n[54]=h("circle",{cx:"12",cy:"12",r:"9"},null,-1)),n[55]||(n[55]=h("path",{d:"M12 7v5l3 3"},null,-1))],64)):t.name==="chevron-down"?(X(),K("path",Lx)):t.name==="chevron-right"?(X(),K("path",Dx)):t.name==="settings"?(X(),K(Ve,{key:26},[n[56]||(n[56]=cr('<circle cx="12" cy="12" r="3" data-v-2c933625></circle><path d="M12 1v2" data-v-2c933625></path><path d="M12 21v2" data-v-2c933625></path><path d="M4.2 4.2l1.4 1.4" data-v-2c933625></path><path d="M18.4 18.4l1.4 1.4" data-v-2c933625></path><path d="M1 12h2" data-v-2c933625></path><path d="M21 12h2" data-v-2c933625></path><path d="M4.2 19.8l1.4-1.4" data-v-2c933625></path><path d="M18.4 5.6l1.4-1.4" data-v-2c933625></path>',9))],64)):(X(),K(Ve,{key:27},[n[57]||(n[57]=h("circle",{cx:"12",cy:"12",r:"8"},null,-1)),n[58]||(n[58]=h("path",{d:"M12 8v4"},null,-1)),n[59]||(n[59]=h("path",{d:"M12 16h.01"},null,-1))],64))],2))}});const $e=Mn(Nx,[["__scopeId","data-v-2c933625"]]);const Ux={class:"dashboard"},Fx={class:"dashboard-header"},Ox={class:"header-links"},Bx={class:"command-strip"},kx={class:"strip-item"},Vx={class:"strip-item"},zx={class:"muted"},Gx={class:"strip-item"},Hx={class:"strip-item"},Wx={class:"summary-grid"},$x={class:"tile-icon"},Xx={class:"tile-main"},qx={key:1,class:"tile-meta"},Yx={class:"console-grid"},jx={class:"panel"},Kx={class:"panel-header"},Zx={class:"axis-grid"},Jx={class:"panel"},Qx={class:"panel-header"},eS={class:"progress-block"},tS={class:"progress-row"},nS={class:"progress-track"},iS={class:"panel"},sS={class:"panel-header"},rS={class:"data-grid"},oS={class:"data-cell"},aS={class:"data-cell"},lS={class:"data-cell wide"},cS={class:"panel"},uS={class:"panel-header"},dS={class:"sequence-state"},fS={key:0,class:"progress-track"},hS={key:1,class:"muted"},pS={class:"log-panel"},mS={class:"log-container"},gS={key:0,class:"log-empty"},_S={key:1,class:"log-list"},vS={class:"log-time"},xS={class:"log-message"},SS={__name:"DashboardView",setup(t){const e=Er(),n=[{key:"yaw",label:"Yaw"},{key:"pitch",label:"Pitch"},{key:"roll",label:"Roll"}],i=Xe(()=>e.logs.slice(-20).reverse()),s=Xe(()=>o(e.lift.position_mm/1e3*100)),r=Xe(()=>[{icon:"gimbal",label:"云台",value:e.gimbal.enabled?"运行中":"已停止",badge:e.gimbal.enabled?"在线":"离线",badgeVariant:e.gimbal.enabled?"success":"default",color:"accent"},{icon:"lift",label:"升降",value:e.lift.position_mm.toFixed(0)+" mm",badge:e.lift.enabled?"运行":"停止",badgeVariant:e.lift.enabled?"success":"default",color:"blue"},{icon:"vehicle",label:"底盘",value:e.chassis.speed.toFixed(2)+" m/s",meta:"档位 "+e.chassis.gear,color:"green"},{icon:"battery",label:"电池",value:e.chassis.battery_soc.toFixed(0)+"%",meta:e.chassis.battery_voltage.toFixed(1)+"V",color:"accent"}]);function o(c){return Math.max(0,Math.min(100,Number.isFinite(c)?c:0))}function a(c,u=0){return(Number.isFinite(c)?c:0).toFixed(u)}function l(){e.clearLogs()}return(c,u)=>{const f=sc("router-link");return X(),K("div",Ux,[h("header",Fx,[u[2]||(u[2]=h("div",null,[h("p",{class:"eyebrow"},"CONTROL CONSOLE"),h("h1",null,"系统总控台"),h("p",{class:"subtitle"},"车辆、云台、升降、传感器与序列执行状态")],-1)),h("div",Ox,[pe(f,{to:"/sequence",class:"quick-link"},{default:Ye(()=>[pe(B($e),{name:"sequence",size:"sm"}),u[0]||(u[0]=et(" 序列 ",-1))]),_:1}),pe(f,{to:"/logs",class:"quick-link"},{default:Ye(()=>[pe(B($e),{name:"logs",size:"sm"}),u[1]||(u[1]=et(" 日志 ",-1))]),_:1})])]),h("section",Bx,[h("div",kx,[h("span",{class:Ge(["status-dot",{online:B(e).connected}])},null,2),u[3]||(u[3]=h("span",{class:"strip-label"},"连接",-1)),h("strong",null,le(B(e).connected?"已连接":"未连接"),1)]),h("div",Vx,[u[4]||(u[4]=h("span",{class:"strip-label"},"电池",-1)),h("strong",null,le(a(B(e).chassis.battery_soc,0))+"%",1),h("span",zx,le(a(B(e).chassis.battery_voltage,1))+"V",1)]),h("div",Gx,[u[5]||(u[5]=h("span",{class:"strip-label"},"档位",-1)),h("strong",null,le(B(e).chassis.gear),1)]),h("div",Hx,[u[6]||(u[6]=h("span",{class:"strip-label"},"序列",-1)),h("strong",null,le(B(e).sequenceRunning?"运行中":"空闲"),1)])]),h("section",Wx,[(X(!0),K(Ve,null,At(r.value,d=>(X(),K("article",{key:d.label,class:Ge(["summary-tile",d.color])},[h("div",$x,[pe(B($e),{name:d.icon,size:"md"},null,8,["name"])]),h("div",Xx,[h("span",null,le(d.label),1),h("strong",null,le(d.value),1)]),d.badge?(X(),Ai(B(ho),{key:0,variant:d.badgeVariant,dot:""},{default:Ye(()=>[et(le(d.badge),1)]),_:2},1032,["variant"])):(X(),K("span",qx,le(d.meta),1))],2))),128))]),h("section",Yx,[h("article",jx,[h("div",Kx,[u[8]||(u[8]=h("div",null,[h("h2",null,"云台姿态"),h("span",null,"Yaw / Pitch / Roll")],-1)),pe(f,{to:"/gimbal"},{default:Ye(()=>[...u[7]||(u[7]=[et("控制",-1)])]),_:1})]),h("div",Zx,[(X(),K(Ve,null,At(n,d=>h("div",{key:d.key,class:"axis-cell"},[h("span",null,le(d.label),1),h("strong",null,le(a(B(e).gimbal[d.key],1))+"°",1)])),64))])]),h("article",Jx,[h("div",Qx,[u[10]||(u[10]=h("div",null,[h("h2",null,"升降位置"),h("span",null,"0 - 1000 mm")],-1)),pe(f,{to:"/lift"},{default:Ye(()=>[...u[9]||(u[9]=[et("控制",-1)])]),_:1})]),h("div",eS,[h("div",tS,[u[11]||(u[11]=h("span",null,"当前高度",-1)),h("strong",null,le(a(B(e).lift.position_mm,0))+" mm",1)]),h("div",nS,[h("div",{class:"progress-fill",style:Ci({width:s.value+"%"})},null,4)]),u[12]||(u[12]=h("div",{class:"scale-row"},[h("span",null,"0"),h("span",null,"500"),h("span",null,"1000")],-1))])]),h("article",iS,[h("div",sS,[u[14]||(u[14]=h("div",null,[h("h2",null,"底盘状态"),h("span",null,"速度 / 转向 / 里程")],-1)),pe(f,{to:"/chassis"},{default:Ye(()=>[...u[13]||(u[13]=[et("控制",-1)])]),_:1})]),h("div",rS,[h("div",oS,[u[15]||(u[15]=h("span",null,"速度",-1)),h("strong",null,le(a(B(e).chassis.speed,2))+" m/s",1)]),h("div",aS,[u[16]||(u[16]=h("span",null,"转向",-1)),h("strong",null,le(a(B(e).chassis.steering,1))+"°",1)]),h("div",lS,[u[17]||(u[17]=h("span",null,"里程",-1)),h("strong",null,"X "+le(a(B(e).chassis.odom_x,2))+" / Y "+le(a(B(e).chassis.odom_y,2)),1)])])]),h("article",cS,[h("div",uS,[u[19]||(u[19]=h("div",null,[h("h2",null,"序列执行"),h("span",null,"自动化任务状态")],-1)),pe(f,{to:"/sequence"},{default:Ye(()=>[...u[18]||(u[18]=[et("管理",-1)])]),_:1})]),h("div",dS,[pe(B(ho),{variant:B(e).sequenceRunning?"success":"default",dot:""},{default:Ye(()=>[et(le(B(e).sequenceRunning?"运行中":"空闲"),1)]),_:1},8,["variant"]),B(e).sequenceRunning?(X(),K("div",fS,[...u[20]||(u[20]=[h("div",{class:"progress-fill indeterminate"},null,-1)])])):(X(),K("span",hS,"当前没有运行中的序列"))])])]),h("section",pS,[h("div",{class:"panel-header"},[u[21]||(u[21]=h("div",null,[h("h2",null,"系统日志"),h("span",null,"最近 20 条运行信息")],-1)),h("button",{class:"text-button",onClick:l},"清空")]),h("div",mS,[B(e).logs.length===0?(X(),K("div",gS,[pe(B($e),{name:"terminal",size:"lg"}),u[22]||(u[22]=h("span",null,"暂无日志",-1))])):(X(),K("div",_S,[(X(!0),K(Ve,null,At(i.value,(d,p)=>(X(),K("div",{key:p,class:Ge(["log-item","log-"+d.level])},[h("span",vS,le(d.time),1),h("span",xS,le(d.message),1)],2))),128))]))])])])}}},MS=Mn(SS,[["__scopeId","data-v-9f25aed1"]]);/**
 * @license
 * Copyright 2010-2026 Three.js Authors
 * SPDX-License-Identifier: MIT
 */const Du="184",yS=0,Sf=1,bS=2,sa=1,ES=2,Gr=3,as=0,xn=1,Ti=2,Ii=0,ur=1,Mf=2,yf=3,bf=4,TS=5,bs=100,AS=101,wS=102,CS=103,RS=104,PS=200,IS=201,LS=202,DS=203,xc=204,Sc=205,NS=206,US=207,FS=208,OS=209,BS=210,kS=211,VS=212,zS=213,GS=214,Mc=0,yc=1,bc=2,vr=3,Ec=4,Tc=5,Ac=6,wc=7,Nu=0,HS=1,WS=2,li=0,mm=1,gm=2,_m=3,vm=4,xm=5,Sm=6,Mm=7,ym=300,Ls=301,xr=302,vl=303,xl=304,qa=306,Cc=1e3,wi=1001,Rc=1002,en=1003,$S=1004,Io=1005,ln=1006,Sl=1007,As=1008,Tn=1009,bm=1010,Em=1011,po=1012,Uu=1013,di=1014,ri=1015,Fi=1016,Fu=1017,Ou=1018,mo=1020,Tm=35902,Am=35899,wm=1021,Cm=1022,Bn=1023,Oi=1026,ws=1027,Rm=1028,Bu=1029,Ds=1030,ku=1031,Vu=1033,ra=33776,oa=33777,aa=33778,la=33779,Pc=35840,Ic=35841,Lc=35842,Dc=35843,Nc=36196,Uc=37492,Fc=37496,Oc=37488,Bc=37489,Sa=37490,kc=37491,Vc=37808,zc=37809,Gc=37810,Hc=37811,Wc=37812,$c=37813,Xc=37814,qc=37815,Yc=37816,jc=37817,Kc=37818,Zc=37819,Jc=37820,Qc=37821,eu=36492,tu=36494,nu=36495,iu=36283,su=36284,Ma=36285,ru=36286,XS=3200,ou=0,qS=1,is="",Ln="srgb",ya="srgb-linear",ba="linear",Tt="srgb",Vs=7680,Ef=519,YS=512,jS=513,KS=514,zu=515,ZS=516,JS=517,Gu=518,QS=519,Tf=35044,Af="300 es",oi=2e3,go=2001;function eM(t){for(let e=t.length-1;e>=0;--e)if(t[e]>=65535)return!0;return!1}function Ea(t){return document.createElementNS("http://www.w3.org/1999/xhtml",t)}function tM(){const t=Ea("canvas");return t.style.display="block",t}const wf={};function Cf(...t){const e="THREE."+t.shift();console.log(e,...t)}function Pm(t){const e=t[0];if(typeof e=="string"&&e.startsWith("TSL:")){const n=t[1];n&&n.isStackTrace?t[0]+=" "+n.getLocation():t[1]='Stack trace not available. Enable "THREE.Node.captureStackTrace" to capture stack traces.'}return t}function tt(...t){t=Pm(t);const e="THREE."+t.shift();{const n=t[0];n&&n.isStackTrace?console.warn(n.getError(e)):console.warn(e,...t)}}function gt(...t){t=Pm(t);const e="THREE."+t.shift();{const n=t[0];n&&n.isStackTrace?console.error(n.getError(e)):console.error(e,...t)}}function au(...t){const e=t.join(" ");e in wf||(wf[e]=!0,tt(...t))}function nM(t,e,n){return new Promise(function(i,s){function r(){switch(t.clientWaitSync(e,t.SYNC_FLUSH_COMMANDS_BIT,0)){case t.WAIT_FAILED:s();break;case t.TIMEOUT_EXPIRED:setTimeout(r,n);break;default:i()}}setTimeout(r,n)})}const iM={[Mc]:yc,[bc]:Ac,[Ec]:wc,[vr]:Tc,[yc]:Mc,[Ac]:bc,[wc]:Ec,[Tc]:vr};class Us{addEventListener(e,n){this._listeners===void 0&&(this._listeners={});const i=this._listeners;i[e]===void 0&&(i[e]=[]),i[e].indexOf(n)===-1&&i[e].push(n)}hasEventListener(e,n){const i=this._listeners;return i===void 0?!1:i[e]!==void 0&&i[e].indexOf(n)!==-1}removeEventListener(e,n){const i=this._listeners;if(i===void 0)return;const s=i[e];if(s!==void 0){const r=s.indexOf(n);r!==-1&&s.splice(r,1)}}dispatchEvent(e){const n=this._listeners;if(n===void 0)return;const i=n[e.type];if(i!==void 0){e.target=this;const s=i.slice(0);for(let r=0,o=s.length;r<o;r++)s[r].call(this,e);e.target=null}}}const nn=["00","01","02","03","04","05","06","07","08","09","0a","0b","0c","0d","0e","0f","10","11","12","13","14","15","16","17","18","19","1a","1b","1c","1d","1e","1f","20","21","22","23","24","25","26","27","28","29","2a","2b","2c","2d","2e","2f","30","31","32","33","34","35","36","37","38","39","3a","3b","3c","3d","3e","3f","40","41","42","43","44","45","46","47","48","49","4a","4b","4c","4d","4e","4f","50","51","52","53","54","55","56","57","58","59","5a","5b","5c","5d","5e","5f","60","61","62","63","64","65","66","67","68","69","6a","6b","6c","6d","6e","6f","70","71","72","73","74","75","76","77","78","79","7a","7b","7c","7d","7e","7f","80","81","82","83","84","85","86","87","88","89","8a","8b","8c","8d","8e","8f","90","91","92","93","94","95","96","97","98","99","9a","9b","9c","9d","9e","9f","a0","a1","a2","a3","a4","a5","a6","a7","a8","a9","aa","ab","ac","ad","ae","af","b0","b1","b2","b3","b4","b5","b6","b7","b8","b9","ba","bb","bc","bd","be","bf","c0","c1","c2","c3","c4","c5","c6","c7","c8","c9","ca","cb","cc","cd","ce","cf","d0","d1","d2","d3","d4","d5","d6","d7","d8","d9","da","db","dc","dd","de","df","e0","e1","e2","e3","e4","e5","e6","e7","e8","e9","ea","eb","ec","ed","ee","ef","f0","f1","f2","f3","f4","f5","f6","f7","f8","f9","fa","fb","fc","fd","fe","ff"];let Rf=1234567;const eo=Math.PI/180,_o=180/Math.PI;function Tr(){const t=Math.random()*4294967295|0,e=Math.random()*4294967295|0,n=Math.random()*4294967295|0,i=Math.random()*4294967295|0;return(nn[t&255]+nn[t>>8&255]+nn[t>>16&255]+nn[t>>24&255]+"-"+nn[e&255]+nn[e>>8&255]+"-"+nn[e>>16&15|64]+nn[e>>24&255]+"-"+nn[n&63|128]+nn[n>>8&255]+"-"+nn[n>>16&255]+nn[n>>24&255]+nn[i&255]+nn[i>>8&255]+nn[i>>16&255]+nn[i>>24&255]).toLowerCase()}function ft(t,e,n){return Math.max(e,Math.min(n,t))}function Hu(t,e){return(t%e+e)%e}function sM(t,e,n,i,s){return i+(t-e)*(s-i)/(n-e)}function rM(t,e,n){return t!==e?(n-t)/(e-t):0}function to(t,e,n){return(1-n)*t+n*e}function oM(t,e,n,i){return to(t,e,1-Math.exp(-n*i))}function aM(t,e=1){return e-Math.abs(Hu(t,e*2)-e)}function lM(t,e,n){return t<=e?0:t>=n?1:(t=(t-e)/(n-e),t*t*(3-2*t))}function cM(t,e,n){return t<=e?0:t>=n?1:(t=(t-e)/(n-e),t*t*t*(t*(t*6-15)+10))}function uM(t,e){return t+Math.floor(Math.random()*(e-t+1))}function dM(t,e){return t+Math.random()*(e-t)}function fM(t){return t*(.5-Math.random())}function hM(t){t!==void 0&&(Rf=t);let e=Rf+=1831565813;return e=Math.imul(e^e>>>15,e|1),e^=e+Math.imul(e^e>>>7,e|61),((e^e>>>14)>>>0)/4294967296}function pM(t){return t*eo}function mM(t){return t*_o}function gM(t){return(t&t-1)===0&&t!==0}function _M(t){return Math.pow(2,Math.ceil(Math.log(t)/Math.LN2))}function vM(t){return Math.pow(2,Math.floor(Math.log(t)/Math.LN2))}function xM(t,e,n,i,s){const r=Math.cos,o=Math.sin,a=r(n/2),l=o(n/2),c=r((e+i)/2),u=o((e+i)/2),f=r((e-i)/2),d=o((e-i)/2),p=r((i-e)/2),g=o((i-e)/2);switch(s){case"XYX":t.set(a*u,l*f,l*d,a*c);break;case"YZY":t.set(l*d,a*u,l*f,a*c);break;case"ZXZ":t.set(l*f,l*d,a*u,a*c);break;case"XZX":t.set(a*u,l*g,l*p,a*c);break;case"YXY":t.set(l*p,a*u,l*g,a*c);break;case"ZYZ":t.set(l*g,l*p,a*u,a*c);break;default:tt("MathUtils: .setQuaternionFromProperEuler() encountered an unknown order: "+s)}}function nr(t,e){switch(e.constructor){case Float32Array:return t;case Uint32Array:return t/4294967295;case Uint16Array:return t/65535;case Uint8Array:return t/255;case Int32Array:return Math.max(t/2147483647,-1);case Int16Array:return Math.max(t/32767,-1);case Int8Array:return Math.max(t/127,-1);default:throw new Error("Invalid component type.")}}function dn(t,e){switch(e.constructor){case Float32Array:return t;case Uint32Array:return Math.round(t*4294967295);case Uint16Array:return Math.round(t*65535);case Uint8Array:return Math.round(t*255);case Int32Array:return Math.round(t*2147483647);case Int16Array:return Math.round(t*32767);case Int8Array:return Math.round(t*127);default:throw new Error("Invalid component type.")}}const Ml={DEG2RAD:eo,RAD2DEG:_o,generateUUID:Tr,clamp:ft,euclideanModulo:Hu,mapLinear:sM,inverseLerp:rM,lerp:to,damp:oM,pingpong:aM,smoothstep:lM,smootherstep:cM,randInt:uM,randFloat:dM,randFloatSpread:fM,seededRandom:hM,degToRad:pM,radToDeg:mM,isPowerOfTwo:gM,ceilPowerOfTwo:_M,floorPowerOfTwo:vM,setQuaternionFromProperEuler:xM,normalize:dn,denormalize:nr},ju=class ju{constructor(e=0,n=0){this.x=e,this.y=n}get width(){return this.x}set width(e){this.x=e}get height(){return this.y}set height(e){this.y=e}set(e,n){return this.x=e,this.y=n,this}setScalar(e){return this.x=e,this.y=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setComponent(e,n){switch(e){case 0:this.x=n;break;case 1:this.y=n;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y)}copy(e){return this.x=e.x,this.y=e.y,this}add(e){return this.x+=e.x,this.y+=e.y,this}addScalar(e){return this.x+=e,this.y+=e,this}addVectors(e,n){return this.x=e.x+n.x,this.y=e.y+n.y,this}addScaledVector(e,n){return this.x+=e.x*n,this.y+=e.y*n,this}sub(e){return this.x-=e.x,this.y-=e.y,this}subScalar(e){return this.x-=e,this.y-=e,this}subVectors(e,n){return this.x=e.x-n.x,this.y=e.y-n.y,this}multiply(e){return this.x*=e.x,this.y*=e.y,this}multiplyScalar(e){return this.x*=e,this.y*=e,this}divide(e){return this.x/=e.x,this.y/=e.y,this}divideScalar(e){return this.multiplyScalar(1/e)}applyMatrix3(e){const n=this.x,i=this.y,s=e.elements;return this.x=s[0]*n+s[3]*i+s[6],this.y=s[1]*n+s[4]*i+s[7],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this}clamp(e,n){return this.x=ft(this.x,e.x,n.x),this.y=ft(this.y,e.y,n.y),this}clampScalar(e,n){return this.x=ft(this.x,e,n),this.y=ft(this.y,e,n),this}clampLength(e,n){const i=this.length();return this.divideScalar(i||1).multiplyScalar(ft(i,e,n))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this}negate(){return this.x=-this.x,this.y=-this.y,this}dot(e){return this.x*e.x+this.y*e.y}cross(e){return this.x*e.y-this.y*e.x}lengthSq(){return this.x*this.x+this.y*this.y}length(){return Math.sqrt(this.x*this.x+this.y*this.y)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)}normalize(){return this.divideScalar(this.length()||1)}angle(){return Math.atan2(-this.y,-this.x)+Math.PI}angleTo(e){const n=Math.sqrt(this.lengthSq()*e.lengthSq());if(n===0)return Math.PI/2;const i=this.dot(e)/n;return Math.acos(ft(i,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const n=this.x-e.x,i=this.y-e.y;return n*n+i*i}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,n){return this.x+=(e.x-this.x)*n,this.y+=(e.y-this.y)*n,this}lerpVectors(e,n,i){return this.x=e.x+(n.x-e.x)*i,this.y=e.y+(n.y-e.y)*i,this}equals(e){return e.x===this.x&&e.y===this.y}fromArray(e,n=0){return this.x=e[n],this.y=e[n+1],this}toArray(e=[],n=0){return e[n]=this.x,e[n+1]=this.y,e}fromBufferAttribute(e,n){return this.x=e.getX(n),this.y=e.getY(n),this}rotateAround(e,n){const i=Math.cos(n),s=Math.sin(n),r=this.x-e.x,o=this.y-e.y;return this.x=r*i-o*s+e.x,this.y=r*s+o*i+e.y,this}random(){return this.x=Math.random(),this.y=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y}};ju.prototype.isVector2=!0;let xt=ju;class Ar{constructor(e=0,n=0,i=0,s=1){this.isQuaternion=!0,this._x=e,this._y=n,this._z=i,this._w=s}static slerpFlat(e,n,i,s,r,o,a){let l=i[s+0],c=i[s+1],u=i[s+2],f=i[s+3],d=r[o+0],p=r[o+1],g=r[o+2],M=r[o+3];if(f!==M||l!==d||c!==p||u!==g){let _=l*d+c*p+u*g+f*M;_<0&&(d=-d,p=-p,g=-g,M=-M,_=-_);let m=1-a;if(_<.9995){const v=Math.acos(_),w=Math.sin(v);m=Math.sin(m*v)/w,a=Math.sin(a*v)/w,l=l*m+d*a,c=c*m+p*a,u=u*m+g*a,f=f*m+M*a}else{l=l*m+d*a,c=c*m+p*a,u=u*m+g*a,f=f*m+M*a;const v=1/Math.sqrt(l*l+c*c+u*u+f*f);l*=v,c*=v,u*=v,f*=v}}e[n]=l,e[n+1]=c,e[n+2]=u,e[n+3]=f}static multiplyQuaternionsFlat(e,n,i,s,r,o){const a=i[s],l=i[s+1],c=i[s+2],u=i[s+3],f=r[o],d=r[o+1],p=r[o+2],g=r[o+3];return e[n]=a*g+u*f+l*p-c*d,e[n+1]=l*g+u*d+c*f-a*p,e[n+2]=c*g+u*p+a*d-l*f,e[n+3]=u*g-a*f-l*d-c*p,e}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get w(){return this._w}set w(e){this._w=e,this._onChangeCallback()}set(e,n,i,s){return this._x=e,this._y=n,this._z=i,this._w=s,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._w)}copy(e){return this._x=e.x,this._y=e.y,this._z=e.z,this._w=e.w,this._onChangeCallback(),this}setFromEuler(e,n=!0){const i=e._x,s=e._y,r=e._z,o=e._order,a=Math.cos,l=Math.sin,c=a(i/2),u=a(s/2),f=a(r/2),d=l(i/2),p=l(s/2),g=l(r/2);switch(o){case"XYZ":this._x=d*u*f+c*p*g,this._y=c*p*f-d*u*g,this._z=c*u*g+d*p*f,this._w=c*u*f-d*p*g;break;case"YXZ":this._x=d*u*f+c*p*g,this._y=c*p*f-d*u*g,this._z=c*u*g-d*p*f,this._w=c*u*f+d*p*g;break;case"ZXY":this._x=d*u*f-c*p*g,this._y=c*p*f+d*u*g,this._z=c*u*g+d*p*f,this._w=c*u*f-d*p*g;break;case"ZYX":this._x=d*u*f-c*p*g,this._y=c*p*f+d*u*g,this._z=c*u*g-d*p*f,this._w=c*u*f+d*p*g;break;case"YZX":this._x=d*u*f+c*p*g,this._y=c*p*f+d*u*g,this._z=c*u*g-d*p*f,this._w=c*u*f-d*p*g;break;case"XZY":this._x=d*u*f-c*p*g,this._y=c*p*f-d*u*g,this._z=c*u*g+d*p*f,this._w=c*u*f+d*p*g;break;default:tt("Quaternion: .setFromEuler() encountered an unknown order: "+o)}return n===!0&&this._onChangeCallback(),this}setFromAxisAngle(e,n){const i=n/2,s=Math.sin(i);return this._x=e.x*s,this._y=e.y*s,this._z=e.z*s,this._w=Math.cos(i),this._onChangeCallback(),this}setFromRotationMatrix(e){const n=e.elements,i=n[0],s=n[4],r=n[8],o=n[1],a=n[5],l=n[9],c=n[2],u=n[6],f=n[10],d=i+a+f;if(d>0){const p=.5/Math.sqrt(d+1);this._w=.25/p,this._x=(u-l)*p,this._y=(r-c)*p,this._z=(o-s)*p}else if(i>a&&i>f){const p=2*Math.sqrt(1+i-a-f);this._w=(u-l)/p,this._x=.25*p,this._y=(s+o)/p,this._z=(r+c)/p}else if(a>f){const p=2*Math.sqrt(1+a-i-f);this._w=(r-c)/p,this._x=(s+o)/p,this._y=.25*p,this._z=(l+u)/p}else{const p=2*Math.sqrt(1+f-i-a);this._w=(o-s)/p,this._x=(r+c)/p,this._y=(l+u)/p,this._z=.25*p}return this._onChangeCallback(),this}setFromUnitVectors(e,n){let i=e.dot(n)+1;return i<1e-8?(i=0,Math.abs(e.x)>Math.abs(e.z)?(this._x=-e.y,this._y=e.x,this._z=0,this._w=i):(this._x=0,this._y=-e.z,this._z=e.y,this._w=i)):(this._x=e.y*n.z-e.z*n.y,this._y=e.z*n.x-e.x*n.z,this._z=e.x*n.y-e.y*n.x,this._w=i),this.normalize()}angleTo(e){return 2*Math.acos(Math.abs(ft(this.dot(e),-1,1)))}rotateTowards(e,n){const i=this.angleTo(e);if(i===0)return this;const s=Math.min(1,n/i);return this.slerp(e,s),this}identity(){return this.set(0,0,0,1)}invert(){return this.conjugate()}conjugate(){return this._x*=-1,this._y*=-1,this._z*=-1,this._onChangeCallback(),this}dot(e){return this._x*e._x+this._y*e._y+this._z*e._z+this._w*e._w}lengthSq(){return this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w}length(){return Math.sqrt(this._x*this._x+this._y*this._y+this._z*this._z+this._w*this._w)}normalize(){let e=this.length();return e===0?(this._x=0,this._y=0,this._z=0,this._w=1):(e=1/e,this._x=this._x*e,this._y=this._y*e,this._z=this._z*e,this._w=this._w*e),this._onChangeCallback(),this}multiply(e){return this.multiplyQuaternions(this,e)}premultiply(e){return this.multiplyQuaternions(e,this)}multiplyQuaternions(e,n){const i=e._x,s=e._y,r=e._z,o=e._w,a=n._x,l=n._y,c=n._z,u=n._w;return this._x=i*u+o*a+s*c-r*l,this._y=s*u+o*l+r*a-i*c,this._z=r*u+o*c+i*l-s*a,this._w=o*u-i*a-s*l-r*c,this._onChangeCallback(),this}slerp(e,n){let i=e._x,s=e._y,r=e._z,o=e._w,a=this.dot(e);a<0&&(i=-i,s=-s,r=-r,o=-o,a=-a);let l=1-n;if(a<.9995){const c=Math.acos(a),u=Math.sin(c);l=Math.sin(l*c)/u,n=Math.sin(n*c)/u,this._x=this._x*l+i*n,this._y=this._y*l+s*n,this._z=this._z*l+r*n,this._w=this._w*l+o*n,this._onChangeCallback()}else this._x=this._x*l+i*n,this._y=this._y*l+s*n,this._z=this._z*l+r*n,this._w=this._w*l+o*n,this.normalize();return this}slerpQuaternions(e,n,i){return this.copy(e).slerp(n,i)}random(){const e=2*Math.PI*Math.random(),n=2*Math.PI*Math.random(),i=Math.random(),s=Math.sqrt(1-i),r=Math.sqrt(i);return this.set(s*Math.sin(e),s*Math.cos(e),r*Math.sin(n),r*Math.cos(n))}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._w===this._w}fromArray(e,n=0){return this._x=e[n],this._y=e[n+1],this._z=e[n+2],this._w=e[n+3],this._onChangeCallback(),this}toArray(e=[],n=0){return e[n]=this._x,e[n+1]=this._y,e[n+2]=this._z,e[n+3]=this._w,e}fromBufferAttribute(e,n){return this._x=e.getX(n),this._y=e.getY(n),this._z=e.getZ(n),this._w=e.getW(n),this._onChangeCallback(),this}toJSON(){return this.toArray()}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._w}}const Ku=class Ku{constructor(e=0,n=0,i=0){this.x=e,this.y=n,this.z=i}set(e,n,i){return i===void 0&&(i=this.z),this.x=e,this.y=n,this.z=i,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setComponent(e,n){switch(e){case 0:this.x=n;break;case 1:this.y=n;break;case 2:this.z=n;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this}addVectors(e,n){return this.x=e.x+n.x,this.y=e.y+n.y,this.z=e.z+n.z,this}addScaledVector(e,n){return this.x+=e.x*n,this.y+=e.y*n,this.z+=e.z*n,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this}subVectors(e,n){return this.x=e.x-n.x,this.y=e.y-n.y,this.z=e.z-n.z,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this}multiplyVectors(e,n){return this.x=e.x*n.x,this.y=e.y*n.y,this.z=e.z*n.z,this}applyEuler(e){return this.applyQuaternion(Pf.setFromEuler(e))}applyAxisAngle(e,n){return this.applyQuaternion(Pf.setFromAxisAngle(e,n))}applyMatrix3(e){const n=this.x,i=this.y,s=this.z,r=e.elements;return this.x=r[0]*n+r[3]*i+r[6]*s,this.y=r[1]*n+r[4]*i+r[7]*s,this.z=r[2]*n+r[5]*i+r[8]*s,this}applyNormalMatrix(e){return this.applyMatrix3(e).normalize()}applyMatrix4(e){const n=this.x,i=this.y,s=this.z,r=e.elements,o=1/(r[3]*n+r[7]*i+r[11]*s+r[15]);return this.x=(r[0]*n+r[4]*i+r[8]*s+r[12])*o,this.y=(r[1]*n+r[5]*i+r[9]*s+r[13])*o,this.z=(r[2]*n+r[6]*i+r[10]*s+r[14])*o,this}applyQuaternion(e){const n=this.x,i=this.y,s=this.z,r=e.x,o=e.y,a=e.z,l=e.w,c=2*(o*s-a*i),u=2*(a*n-r*s),f=2*(r*i-o*n);return this.x=n+l*c+o*f-a*u,this.y=i+l*u+a*c-r*f,this.z=s+l*f+r*u-o*c,this}project(e){return this.applyMatrix4(e.matrixWorldInverse).applyMatrix4(e.projectionMatrix)}unproject(e){return this.applyMatrix4(e.projectionMatrixInverse).applyMatrix4(e.matrixWorld)}transformDirection(e){const n=this.x,i=this.y,s=this.z,r=e.elements;return this.x=r[0]*n+r[4]*i+r[8]*s,this.y=r[1]*n+r[5]*i+r[9]*s,this.z=r[2]*n+r[6]*i+r[10]*s,this.normalize()}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this}divideScalar(e){return this.multiplyScalar(1/e)}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this}clamp(e,n){return this.x=ft(this.x,e.x,n.x),this.y=ft(this.y,e.y,n.y),this.z=ft(this.z,e.z,n.z),this}clampScalar(e,n){return this.x=ft(this.x,e,n),this.y=ft(this.y,e,n),this.z=ft(this.z,e,n),this}clampLength(e,n){const i=this.length();return this.divideScalar(i||1).multiplyScalar(ft(i,e,n))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,n){return this.x+=(e.x-this.x)*n,this.y+=(e.y-this.y)*n,this.z+=(e.z-this.z)*n,this}lerpVectors(e,n,i){return this.x=e.x+(n.x-e.x)*i,this.y=e.y+(n.y-e.y)*i,this.z=e.z+(n.z-e.z)*i,this}cross(e){return this.crossVectors(this,e)}crossVectors(e,n){const i=e.x,s=e.y,r=e.z,o=n.x,a=n.y,l=n.z;return this.x=s*l-r*a,this.y=r*o-i*l,this.z=i*a-s*o,this}projectOnVector(e){const n=e.lengthSq();if(n===0)return this.set(0,0,0);const i=e.dot(this)/n;return this.copy(e).multiplyScalar(i)}projectOnPlane(e){return yl.copy(this).projectOnVector(e),this.sub(yl)}reflect(e){return this.sub(yl.copy(e).multiplyScalar(2*this.dot(e)))}angleTo(e){const n=Math.sqrt(this.lengthSq()*e.lengthSq());if(n===0)return Math.PI/2;const i=this.dot(e)/n;return Math.acos(ft(i,-1,1))}distanceTo(e){return Math.sqrt(this.distanceToSquared(e))}distanceToSquared(e){const n=this.x-e.x,i=this.y-e.y,s=this.z-e.z;return n*n+i*i+s*s}manhattanDistanceTo(e){return Math.abs(this.x-e.x)+Math.abs(this.y-e.y)+Math.abs(this.z-e.z)}setFromSpherical(e){return this.setFromSphericalCoords(e.radius,e.phi,e.theta)}setFromSphericalCoords(e,n,i){const s=Math.sin(n)*e;return this.x=s*Math.sin(i),this.y=Math.cos(n)*e,this.z=s*Math.cos(i),this}setFromCylindrical(e){return this.setFromCylindricalCoords(e.radius,e.theta,e.y)}setFromCylindricalCoords(e,n,i){return this.x=e*Math.sin(n),this.y=i,this.z=e*Math.cos(n),this}setFromMatrixPosition(e){const n=e.elements;return this.x=n[12],this.y=n[13],this.z=n[14],this}setFromMatrixScale(e){const n=this.setFromMatrixColumn(e,0).length(),i=this.setFromMatrixColumn(e,1).length(),s=this.setFromMatrixColumn(e,2).length();return this.x=n,this.y=i,this.z=s,this}setFromMatrixColumn(e,n){return this.fromArray(e.elements,n*4)}setFromMatrix3Column(e,n){return this.fromArray(e.elements,n*3)}setFromEuler(e){return this.x=e._x,this.y=e._y,this.z=e._z,this}setFromColor(e){return this.x=e.r,this.y=e.g,this.z=e.b,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z}fromArray(e,n=0){return this.x=e[n],this.y=e[n+1],this.z=e[n+2],this}toArray(e=[],n=0){return e[n]=this.x,e[n+1]=this.y,e[n+2]=this.z,e}fromBufferAttribute(e,n){return this.x=e.getX(n),this.y=e.getY(n),this.z=e.getZ(n),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this}randomDirection(){const e=Math.random()*Math.PI*2,n=Math.random()*2-1,i=Math.sqrt(1-n*n);return this.x=i*Math.cos(e),this.y=n,this.z=i*Math.sin(e),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z}};Ku.prototype.isVector3=!0;let te=Ku;const yl=new te,Pf=new Ar,Zu=class Zu{constructor(e,n,i,s,r,o,a,l,c){this.elements=[1,0,0,0,1,0,0,0,1],e!==void 0&&this.set(e,n,i,s,r,o,a,l,c)}set(e,n,i,s,r,o,a,l,c){const u=this.elements;return u[0]=e,u[1]=s,u[2]=a,u[3]=n,u[4]=r,u[5]=l,u[6]=i,u[7]=o,u[8]=c,this}identity(){return this.set(1,0,0,0,1,0,0,0,1),this}copy(e){const n=this.elements,i=e.elements;return n[0]=i[0],n[1]=i[1],n[2]=i[2],n[3]=i[3],n[4]=i[4],n[5]=i[5],n[6]=i[6],n[7]=i[7],n[8]=i[8],this}extractBasis(e,n,i){return e.setFromMatrix3Column(this,0),n.setFromMatrix3Column(this,1),i.setFromMatrix3Column(this,2),this}setFromMatrix4(e){const n=e.elements;return this.set(n[0],n[4],n[8],n[1],n[5],n[9],n[2],n[6],n[10]),this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,n){const i=e.elements,s=n.elements,r=this.elements,o=i[0],a=i[3],l=i[6],c=i[1],u=i[4],f=i[7],d=i[2],p=i[5],g=i[8],M=s[0],_=s[3],m=s[6],v=s[1],w=s[4],b=s[7],L=s[2],C=s[5],T=s[8];return r[0]=o*M+a*v+l*L,r[3]=o*_+a*w+l*C,r[6]=o*m+a*b+l*T,r[1]=c*M+u*v+f*L,r[4]=c*_+u*w+f*C,r[7]=c*m+u*b+f*T,r[2]=d*M+p*v+g*L,r[5]=d*_+p*w+g*C,r[8]=d*m+p*b+g*T,this}multiplyScalar(e){const n=this.elements;return n[0]*=e,n[3]*=e,n[6]*=e,n[1]*=e,n[4]*=e,n[7]*=e,n[2]*=e,n[5]*=e,n[8]*=e,this}determinant(){const e=this.elements,n=e[0],i=e[1],s=e[2],r=e[3],o=e[4],a=e[5],l=e[6],c=e[7],u=e[8];return n*o*u-n*a*c-i*r*u+i*a*l+s*r*c-s*o*l}invert(){const e=this.elements,n=e[0],i=e[1],s=e[2],r=e[3],o=e[4],a=e[5],l=e[6],c=e[7],u=e[8],f=u*o-a*c,d=a*l-u*r,p=c*r-o*l,g=n*f+i*d+s*p;if(g===0)return this.set(0,0,0,0,0,0,0,0,0);const M=1/g;return e[0]=f*M,e[1]=(s*c-u*i)*M,e[2]=(a*i-s*o)*M,e[3]=d*M,e[4]=(u*n-s*l)*M,e[5]=(s*r-a*n)*M,e[6]=p*M,e[7]=(i*l-c*n)*M,e[8]=(o*n-i*r)*M,this}transpose(){let e;const n=this.elements;return e=n[1],n[1]=n[3],n[3]=e,e=n[2],n[2]=n[6],n[6]=e,e=n[5],n[5]=n[7],n[7]=e,this}getNormalMatrix(e){return this.setFromMatrix4(e).invert().transpose()}transposeIntoArray(e){const n=this.elements;return e[0]=n[0],e[1]=n[3],e[2]=n[6],e[3]=n[1],e[4]=n[4],e[5]=n[7],e[6]=n[2],e[7]=n[5],e[8]=n[8],this}setUvTransform(e,n,i,s,r,o,a){const l=Math.cos(r),c=Math.sin(r);return this.set(i*l,i*c,-i*(l*o+c*a)+o+e,-s*c,s*l,-s*(-c*o+l*a)+a+n,0,0,1),this}scale(e,n){return this.premultiply(bl.makeScale(e,n)),this}rotate(e){return this.premultiply(bl.makeRotation(-e)),this}translate(e,n){return this.premultiply(bl.makeTranslation(e,n)),this}makeTranslation(e,n){return e.isVector2?this.set(1,0,e.x,0,1,e.y,0,0,1):this.set(1,0,e,0,1,n,0,0,1),this}makeRotation(e){const n=Math.cos(e),i=Math.sin(e);return this.set(n,-i,0,i,n,0,0,0,1),this}makeScale(e,n){return this.set(e,0,0,0,n,0,0,0,1),this}equals(e){const n=this.elements,i=e.elements;for(let s=0;s<9;s++)if(n[s]!==i[s])return!1;return!0}fromArray(e,n=0){for(let i=0;i<9;i++)this.elements[i]=e[i+n];return this}toArray(e=[],n=0){const i=this.elements;return e[n]=i[0],e[n+1]=i[1],e[n+2]=i[2],e[n+3]=i[3],e[n+4]=i[4],e[n+5]=i[5],e[n+6]=i[6],e[n+7]=i[7],e[n+8]=i[8],e}clone(){return new this.constructor().fromArray(this.elements)}};Zu.prototype.isMatrix3=!0;let ot=Zu;const bl=new ot,If=new ot().set(.4123908,.3575843,.1804808,.212639,.7151687,.0721923,.0193308,.1191948,.9505322),Lf=new ot().set(3.2409699,-1.5373832,-.4986108,-.9692436,1.8759675,.0415551,.0556301,-.203977,1.0569715);function SM(){const t={enabled:!0,workingColorSpace:ya,spaces:{},convert:function(s,r,o){return this.enabled===!1||r===o||!r||!o||(this.spaces[r].transfer===Tt&&(s.r=Li(s.r),s.g=Li(s.g),s.b=Li(s.b)),this.spaces[r].primaries!==this.spaces[o].primaries&&(s.applyMatrix3(this.spaces[r].toXYZ),s.applyMatrix3(this.spaces[o].fromXYZ)),this.spaces[o].transfer===Tt&&(s.r=dr(s.r),s.g=dr(s.g),s.b=dr(s.b))),s},workingToColorSpace:function(s,r){return this.convert(s,this.workingColorSpace,r)},colorSpaceToWorking:function(s,r){return this.convert(s,r,this.workingColorSpace)},getPrimaries:function(s){return this.spaces[s].primaries},getTransfer:function(s){return s===is?ba:this.spaces[s].transfer},getToneMappingMode:function(s){return this.spaces[s].outputColorSpaceConfig.toneMappingMode||"standard"},getLuminanceCoefficients:function(s,r=this.workingColorSpace){return s.fromArray(this.spaces[r].luminanceCoefficients)},define:function(s){Object.assign(this.spaces,s)},_getMatrix:function(s,r,o){return s.copy(this.spaces[r].toXYZ).multiply(this.spaces[o].fromXYZ)},_getDrawingBufferColorSpace:function(s){return this.spaces[s].outputColorSpaceConfig.drawingBufferColorSpace},_getUnpackColorSpace:function(s=this.workingColorSpace){return this.spaces[s].workingColorSpaceConfig.unpackColorSpace},fromWorkingColorSpace:function(s,r){return au("ColorManagement: .fromWorkingColorSpace() has been renamed to .workingToColorSpace()."),t.workingToColorSpace(s,r)},toWorkingColorSpace:function(s,r){return au("ColorManagement: .toWorkingColorSpace() has been renamed to .colorSpaceToWorking()."),t.colorSpaceToWorking(s,r)}},e=[.64,.33,.3,.6,.15,.06],n=[.2126,.7152,.0722],i=[.3127,.329];return t.define({[ya]:{primaries:e,whitePoint:i,transfer:ba,toXYZ:If,fromXYZ:Lf,luminanceCoefficients:n,workingColorSpaceConfig:{unpackColorSpace:Ln},outputColorSpaceConfig:{drawingBufferColorSpace:Ln}},[Ln]:{primaries:e,whitePoint:i,transfer:Tt,toXYZ:If,fromXYZ:Lf,luminanceCoefficients:n,outputColorSpaceConfig:{drawingBufferColorSpace:Ln}}}),t}const ht=SM();function Li(t){return t<.04045?t*.0773993808:Math.pow(t*.9478672986+.0521327014,2.4)}function dr(t){return t<.0031308?t*12.92:1.055*Math.pow(t,.41666)-.055}let zs;class MM{static getDataURL(e,n="image/png"){if(/^data:/i.test(e.src)||typeof HTMLCanvasElement>"u")return e.src;let i;if(e instanceof HTMLCanvasElement)i=e;else{zs===void 0&&(zs=Ea("canvas")),zs.width=e.width,zs.height=e.height;const s=zs.getContext("2d");e instanceof ImageData?s.putImageData(e,0,0):s.drawImage(e,0,0,e.width,e.height),i=zs}return i.toDataURL(n)}static sRGBToLinear(e){if(typeof HTMLImageElement<"u"&&e instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&e instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&e instanceof ImageBitmap){const n=Ea("canvas");n.width=e.width,n.height=e.height;const i=n.getContext("2d");i.drawImage(e,0,0,e.width,e.height);const s=i.getImageData(0,0,e.width,e.height),r=s.data;for(let o=0;o<r.length;o++)r[o]=Li(r[o]/255)*255;return i.putImageData(s,0,0),n}else if(e.data){const n=e.data.slice(0);for(let i=0;i<n.length;i++)n instanceof Uint8Array||n instanceof Uint8ClampedArray?n[i]=Math.floor(Li(n[i]/255)*255):n[i]=Li(n[i]);return{data:n,width:e.width,height:e.height}}else return tt("ImageUtils.sRGBToLinear(): Unsupported image type. No color space conversion applied."),e}}let yM=0;class Wu{constructor(e=null){this.isSource=!0,Object.defineProperty(this,"id",{value:yM++}),this.uuid=Tr(),this.data=e,this.dataReady=!0,this.version=0}getSize(e){const n=this.data;return typeof HTMLVideoElement<"u"&&n instanceof HTMLVideoElement?e.set(n.videoWidth,n.videoHeight,0):typeof VideoFrame<"u"&&n instanceof VideoFrame?e.set(n.displayWidth,n.displayHeight,0):n!==null?e.set(n.width,n.height,n.depth||0):e.set(0,0,0),e}set needsUpdate(e){e===!0&&this.version++}toJSON(e){const n=e===void 0||typeof e=="string";if(!n&&e.images[this.uuid]!==void 0)return e.images[this.uuid];const i={uuid:this.uuid,url:""},s=this.data;if(s!==null){let r;if(Array.isArray(s)){r=[];for(let o=0,a=s.length;o<a;o++)s[o].isDataTexture?r.push(El(s[o].image)):r.push(El(s[o]))}else r=El(s);i.url=r}return n||(e.images[this.uuid]=i),i}}function El(t){return typeof HTMLImageElement<"u"&&t instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&t instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&t instanceof ImageBitmap?MM.getDataURL(t):t.data?{data:Array.from(t.data),width:t.width,height:t.height,type:t.data.constructor.name}:(tt("Texture: Unable to serialize Texture."),{})}let bM=0;const Tl=new te;class _n extends Us{constructor(e=_n.DEFAULT_IMAGE,n=_n.DEFAULT_MAPPING,i=wi,s=wi,r=ln,o=As,a=Bn,l=Tn,c=_n.DEFAULT_ANISOTROPY,u=is){super(),this.isTexture=!0,Object.defineProperty(this,"id",{value:bM++}),this.uuid=Tr(),this.name="",this.source=new Wu(e),this.mipmaps=[],this.mapping=n,this.channel=0,this.wrapS=i,this.wrapT=s,this.magFilter=r,this.minFilter=o,this.anisotropy=c,this.format=a,this.internalFormat=null,this.type=l,this.offset=new xt(0,0),this.repeat=new xt(1,1),this.center=new xt(0,0),this.rotation=0,this.matrixAutoUpdate=!0,this.matrix=new ot,this.generateMipmaps=!0,this.premultiplyAlpha=!1,this.flipY=!0,this.unpackAlignment=4,this.colorSpace=u,this.userData={},this.updateRanges=[],this.version=0,this.onUpdate=null,this.renderTarget=null,this.isRenderTargetTexture=!1,this.isArrayTexture=!!(e&&e.depth&&e.depth>1),this.pmremVersion=0,this.normalized=!1}get width(){return this.source.getSize(Tl).x}get height(){return this.source.getSize(Tl).y}get depth(){return this.source.getSize(Tl).z}get image(){return this.source.data}set image(e){this.source.data=e}updateMatrix(){this.matrix.setUvTransform(this.offset.x,this.offset.y,this.repeat.x,this.repeat.y,this.rotation,this.center.x,this.center.y)}addUpdateRange(e,n){this.updateRanges.push({start:e,count:n})}clearUpdateRanges(){this.updateRanges.length=0}clone(){return new this.constructor().copy(this)}copy(e){return this.name=e.name,this.source=e.source,this.mipmaps=e.mipmaps.slice(0),this.mapping=e.mapping,this.channel=e.channel,this.wrapS=e.wrapS,this.wrapT=e.wrapT,this.magFilter=e.magFilter,this.minFilter=e.minFilter,this.anisotropy=e.anisotropy,this.format=e.format,this.internalFormat=e.internalFormat,this.type=e.type,this.normalized=e.normalized,this.offset.copy(e.offset),this.repeat.copy(e.repeat),this.center.copy(e.center),this.rotation=e.rotation,this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrix.copy(e.matrix),this.generateMipmaps=e.generateMipmaps,this.premultiplyAlpha=e.premultiplyAlpha,this.flipY=e.flipY,this.unpackAlignment=e.unpackAlignment,this.colorSpace=e.colorSpace,this.renderTarget=e.renderTarget,this.isRenderTargetTexture=e.isRenderTargetTexture,this.isArrayTexture=e.isArrayTexture,this.userData=JSON.parse(JSON.stringify(e.userData)),this.needsUpdate=!0,this}setValues(e){for(const n in e){const i=e[n];if(i===void 0){tt(`Texture.setValues(): parameter '${n}' has value of undefined.`);continue}const s=this[n];if(s===void 0){tt(`Texture.setValues(): property '${n}' does not exist.`);continue}s&&i&&s.isVector2&&i.isVector2||s&&i&&s.isVector3&&i.isVector3||s&&i&&s.isMatrix3&&i.isMatrix3?s.copy(i):this[n]=i}}toJSON(e){const n=e===void 0||typeof e=="string";if(!n&&e.textures[this.uuid]!==void 0)return e.textures[this.uuid];const i={metadata:{version:4.7,type:"Texture",generator:"Texture.toJSON"},uuid:this.uuid,name:this.name,image:this.source.toJSON(e).uuid,mapping:this.mapping,channel:this.channel,repeat:[this.repeat.x,this.repeat.y],offset:[this.offset.x,this.offset.y],center:[this.center.x,this.center.y],rotation:this.rotation,wrap:[this.wrapS,this.wrapT],format:this.format,internalFormat:this.internalFormat,type:this.type,normalized:this.normalized,colorSpace:this.colorSpace,minFilter:this.minFilter,magFilter:this.magFilter,anisotropy:this.anisotropy,flipY:this.flipY,generateMipmaps:this.generateMipmaps,premultiplyAlpha:this.premultiplyAlpha,unpackAlignment:this.unpackAlignment};return Object.keys(this.userData).length>0&&(i.userData=this.userData),n||(e.textures[this.uuid]=i),i}dispose(){this.dispatchEvent({type:"dispose"})}transformUv(e){if(this.mapping!==ym)return e;if(e.applyMatrix3(this.matrix),e.x<0||e.x>1)switch(this.wrapS){case Cc:e.x=e.x-Math.floor(e.x);break;case wi:e.x=e.x<0?0:1;break;case Rc:Math.abs(Math.floor(e.x)%2)===1?e.x=Math.ceil(e.x)-e.x:e.x=e.x-Math.floor(e.x);break}if(e.y<0||e.y>1)switch(this.wrapT){case Cc:e.y=e.y-Math.floor(e.y);break;case wi:e.y=e.y<0?0:1;break;case Rc:Math.abs(Math.floor(e.y)%2)===1?e.y=Math.ceil(e.y)-e.y:e.y=e.y-Math.floor(e.y);break}return this.flipY&&(e.y=1-e.y),e}set needsUpdate(e){e===!0&&(this.version++,this.source.needsUpdate=!0)}set needsPMREMUpdate(e){e===!0&&this.pmremVersion++}}_n.DEFAULT_IMAGE=null;_n.DEFAULT_MAPPING=ym;_n.DEFAULT_ANISOTROPY=1;const Ju=class Ju{constructor(e=0,n=0,i=0,s=1){this.x=e,this.y=n,this.z=i,this.w=s}get width(){return this.z}set width(e){this.z=e}get height(){return this.w}set height(e){this.w=e}set(e,n,i,s){return this.x=e,this.y=n,this.z=i,this.w=s,this}setScalar(e){return this.x=e,this.y=e,this.z=e,this.w=e,this}setX(e){return this.x=e,this}setY(e){return this.y=e,this}setZ(e){return this.z=e,this}setW(e){return this.w=e,this}setComponent(e,n){switch(e){case 0:this.x=n;break;case 1:this.y=n;break;case 2:this.z=n;break;case 3:this.w=n;break;default:throw new Error("index is out of range: "+e)}return this}getComponent(e){switch(e){case 0:return this.x;case 1:return this.y;case 2:return this.z;case 3:return this.w;default:throw new Error("index is out of range: "+e)}}clone(){return new this.constructor(this.x,this.y,this.z,this.w)}copy(e){return this.x=e.x,this.y=e.y,this.z=e.z,this.w=e.w!==void 0?e.w:1,this}add(e){return this.x+=e.x,this.y+=e.y,this.z+=e.z,this.w+=e.w,this}addScalar(e){return this.x+=e,this.y+=e,this.z+=e,this.w+=e,this}addVectors(e,n){return this.x=e.x+n.x,this.y=e.y+n.y,this.z=e.z+n.z,this.w=e.w+n.w,this}addScaledVector(e,n){return this.x+=e.x*n,this.y+=e.y*n,this.z+=e.z*n,this.w+=e.w*n,this}sub(e){return this.x-=e.x,this.y-=e.y,this.z-=e.z,this.w-=e.w,this}subScalar(e){return this.x-=e,this.y-=e,this.z-=e,this.w-=e,this}subVectors(e,n){return this.x=e.x-n.x,this.y=e.y-n.y,this.z=e.z-n.z,this.w=e.w-n.w,this}multiply(e){return this.x*=e.x,this.y*=e.y,this.z*=e.z,this.w*=e.w,this}multiplyScalar(e){return this.x*=e,this.y*=e,this.z*=e,this.w*=e,this}applyMatrix4(e){const n=this.x,i=this.y,s=this.z,r=this.w,o=e.elements;return this.x=o[0]*n+o[4]*i+o[8]*s+o[12]*r,this.y=o[1]*n+o[5]*i+o[9]*s+o[13]*r,this.z=o[2]*n+o[6]*i+o[10]*s+o[14]*r,this.w=o[3]*n+o[7]*i+o[11]*s+o[15]*r,this}divide(e){return this.x/=e.x,this.y/=e.y,this.z/=e.z,this.w/=e.w,this}divideScalar(e){return this.multiplyScalar(1/e)}setAxisAngleFromQuaternion(e){this.w=2*Math.acos(e.w);const n=Math.sqrt(1-e.w*e.w);return n<1e-4?(this.x=1,this.y=0,this.z=0):(this.x=e.x/n,this.y=e.y/n,this.z=e.z/n),this}setAxisAngleFromRotationMatrix(e){let n,i,s,r;const l=e.elements,c=l[0],u=l[4],f=l[8],d=l[1],p=l[5],g=l[9],M=l[2],_=l[6],m=l[10];if(Math.abs(u-d)<.01&&Math.abs(f-M)<.01&&Math.abs(g-_)<.01){if(Math.abs(u+d)<.1&&Math.abs(f+M)<.1&&Math.abs(g+_)<.1&&Math.abs(c+p+m-3)<.1)return this.set(1,0,0,0),this;n=Math.PI;const w=(c+1)/2,b=(p+1)/2,L=(m+1)/2,C=(u+d)/4,T=(f+M)/4,x=(g+_)/4;return w>b&&w>L?w<.01?(i=0,s=.707106781,r=.707106781):(i=Math.sqrt(w),s=C/i,r=T/i):b>L?b<.01?(i=.707106781,s=0,r=.707106781):(s=Math.sqrt(b),i=C/s,r=x/s):L<.01?(i=.707106781,s=.707106781,r=0):(r=Math.sqrt(L),i=T/r,s=x/r),this.set(i,s,r,n),this}let v=Math.sqrt((_-g)*(_-g)+(f-M)*(f-M)+(d-u)*(d-u));return Math.abs(v)<.001&&(v=1),this.x=(_-g)/v,this.y=(f-M)/v,this.z=(d-u)/v,this.w=Math.acos((c+p+m-1)/2),this}setFromMatrixPosition(e){const n=e.elements;return this.x=n[12],this.y=n[13],this.z=n[14],this.w=n[15],this}min(e){return this.x=Math.min(this.x,e.x),this.y=Math.min(this.y,e.y),this.z=Math.min(this.z,e.z),this.w=Math.min(this.w,e.w),this}max(e){return this.x=Math.max(this.x,e.x),this.y=Math.max(this.y,e.y),this.z=Math.max(this.z,e.z),this.w=Math.max(this.w,e.w),this}clamp(e,n){return this.x=ft(this.x,e.x,n.x),this.y=ft(this.y,e.y,n.y),this.z=ft(this.z,e.z,n.z),this.w=ft(this.w,e.w,n.w),this}clampScalar(e,n){return this.x=ft(this.x,e,n),this.y=ft(this.y,e,n),this.z=ft(this.z,e,n),this.w=ft(this.w,e,n),this}clampLength(e,n){const i=this.length();return this.divideScalar(i||1).multiplyScalar(ft(i,e,n))}floor(){return this.x=Math.floor(this.x),this.y=Math.floor(this.y),this.z=Math.floor(this.z),this.w=Math.floor(this.w),this}ceil(){return this.x=Math.ceil(this.x),this.y=Math.ceil(this.y),this.z=Math.ceil(this.z),this.w=Math.ceil(this.w),this}round(){return this.x=Math.round(this.x),this.y=Math.round(this.y),this.z=Math.round(this.z),this.w=Math.round(this.w),this}roundToZero(){return this.x=Math.trunc(this.x),this.y=Math.trunc(this.y),this.z=Math.trunc(this.z),this.w=Math.trunc(this.w),this}negate(){return this.x=-this.x,this.y=-this.y,this.z=-this.z,this.w=-this.w,this}dot(e){return this.x*e.x+this.y*e.y+this.z*e.z+this.w*e.w}lengthSq(){return this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w}length(){return Math.sqrt(this.x*this.x+this.y*this.y+this.z*this.z+this.w*this.w)}manhattanLength(){return Math.abs(this.x)+Math.abs(this.y)+Math.abs(this.z)+Math.abs(this.w)}normalize(){return this.divideScalar(this.length()||1)}setLength(e){return this.normalize().multiplyScalar(e)}lerp(e,n){return this.x+=(e.x-this.x)*n,this.y+=(e.y-this.y)*n,this.z+=(e.z-this.z)*n,this.w+=(e.w-this.w)*n,this}lerpVectors(e,n,i){return this.x=e.x+(n.x-e.x)*i,this.y=e.y+(n.y-e.y)*i,this.z=e.z+(n.z-e.z)*i,this.w=e.w+(n.w-e.w)*i,this}equals(e){return e.x===this.x&&e.y===this.y&&e.z===this.z&&e.w===this.w}fromArray(e,n=0){return this.x=e[n],this.y=e[n+1],this.z=e[n+2],this.w=e[n+3],this}toArray(e=[],n=0){return e[n]=this.x,e[n+1]=this.y,e[n+2]=this.z,e[n+3]=this.w,e}fromBufferAttribute(e,n){return this.x=e.getX(n),this.y=e.getY(n),this.z=e.getZ(n),this.w=e.getW(n),this}random(){return this.x=Math.random(),this.y=Math.random(),this.z=Math.random(),this.w=Math.random(),this}*[Symbol.iterator](){yield this.x,yield this.y,yield this.z,yield this.w}};Ju.prototype.isVector4=!0;let Bt=Ju;class EM extends Us{constructor(e=1,n=1,i={}){super(),i=Object.assign({generateMipmaps:!1,internalFormat:null,minFilter:ln,depthBuffer:!0,stencilBuffer:!1,resolveDepthBuffer:!0,resolveStencilBuffer:!0,depthTexture:null,samples:0,count:1,depth:1,multiview:!1},i),this.isRenderTarget=!0,this.width=e,this.height=n,this.depth=i.depth,this.scissor=new Bt(0,0,e,n),this.scissorTest=!1,this.viewport=new Bt(0,0,e,n),this.textures=[];const s={width:e,height:n,depth:i.depth},r=new _n(s),o=i.count;for(let a=0;a<o;a++)this.textures[a]=r.clone(),this.textures[a].isRenderTargetTexture=!0,this.textures[a].renderTarget=this;this._setTextureOptions(i),this.depthBuffer=i.depthBuffer,this.stencilBuffer=i.stencilBuffer,this.resolveDepthBuffer=i.resolveDepthBuffer,this.resolveStencilBuffer=i.resolveStencilBuffer,this._depthTexture=null,this.depthTexture=i.depthTexture,this.samples=i.samples,this.multiview=i.multiview}_setTextureOptions(e={}){const n={minFilter:ln,generateMipmaps:!1,flipY:!1,internalFormat:null};e.mapping!==void 0&&(n.mapping=e.mapping),e.wrapS!==void 0&&(n.wrapS=e.wrapS),e.wrapT!==void 0&&(n.wrapT=e.wrapT),e.wrapR!==void 0&&(n.wrapR=e.wrapR),e.magFilter!==void 0&&(n.magFilter=e.magFilter),e.minFilter!==void 0&&(n.minFilter=e.minFilter),e.format!==void 0&&(n.format=e.format),e.type!==void 0&&(n.type=e.type),e.anisotropy!==void 0&&(n.anisotropy=e.anisotropy),e.colorSpace!==void 0&&(n.colorSpace=e.colorSpace),e.flipY!==void 0&&(n.flipY=e.flipY),e.generateMipmaps!==void 0&&(n.generateMipmaps=e.generateMipmaps),e.internalFormat!==void 0&&(n.internalFormat=e.internalFormat);for(let i=0;i<this.textures.length;i++)this.textures[i].setValues(n)}get texture(){return this.textures[0]}set texture(e){this.textures[0]=e}set depthTexture(e){this._depthTexture!==null&&(this._depthTexture.renderTarget=null),e!==null&&(e.renderTarget=this),this._depthTexture=e}get depthTexture(){return this._depthTexture}setSize(e,n,i=1){if(this.width!==e||this.height!==n||this.depth!==i){this.width=e,this.height=n,this.depth=i;for(let s=0,r=this.textures.length;s<r;s++)this.textures[s].image.width=e,this.textures[s].image.height=n,this.textures[s].image.depth=i,this.textures[s].isData3DTexture!==!0&&(this.textures[s].isArrayTexture=this.textures[s].image.depth>1);this.dispose()}this.viewport.set(0,0,e,n),this.scissor.set(0,0,e,n)}clone(){return new this.constructor().copy(this)}copy(e){this.width=e.width,this.height=e.height,this.depth=e.depth,this.scissor.copy(e.scissor),this.scissorTest=e.scissorTest,this.viewport.copy(e.viewport),this.textures.length=0;for(let n=0,i=e.textures.length;n<i;n++){this.textures[n]=e.textures[n].clone(),this.textures[n].isRenderTargetTexture=!0,this.textures[n].renderTarget=this;const s=Object.assign({},e.textures[n].image);this.textures[n].source=new Wu(s)}return this.depthBuffer=e.depthBuffer,this.stencilBuffer=e.stencilBuffer,this.resolveDepthBuffer=e.resolveDepthBuffer,this.resolveStencilBuffer=e.resolveStencilBuffer,e.depthTexture!==null&&(this.depthTexture=e.depthTexture.clone()),this.samples=e.samples,this.multiview=e.multiview,this}dispose(){this.dispatchEvent({type:"dispose"})}}class ci extends EM{constructor(e=1,n=1,i={}){super(e,n,i),this.isWebGLRenderTarget=!0}}class Im extends _n{constructor(e=null,n=1,i=1,s=1){super(null),this.isDataArrayTexture=!0,this.image={data:e,width:n,height:i,depth:s},this.magFilter=en,this.minFilter=en,this.wrapR=wi,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1,this.layerUpdates=new Set}addLayerUpdate(e){this.layerUpdates.add(e)}clearLayerUpdates(){this.layerUpdates.clear()}}class TM extends _n{constructor(e=null,n=1,i=1,s=1){super(null),this.isData3DTexture=!0,this.image={data:e,width:n,height:i,depth:s},this.magFilter=en,this.minFilter=en,this.wrapR=wi,this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}const Aa=class Aa{constructor(e,n,i,s,r,o,a,l,c,u,f,d,p,g,M,_){this.elements=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1],e!==void 0&&this.set(e,n,i,s,r,o,a,l,c,u,f,d,p,g,M,_)}set(e,n,i,s,r,o,a,l,c,u,f,d,p,g,M,_){const m=this.elements;return m[0]=e,m[4]=n,m[8]=i,m[12]=s,m[1]=r,m[5]=o,m[9]=a,m[13]=l,m[2]=c,m[6]=u,m[10]=f,m[14]=d,m[3]=p,m[7]=g,m[11]=M,m[15]=_,this}identity(){return this.set(1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1),this}clone(){return new Aa().fromArray(this.elements)}copy(e){const n=this.elements,i=e.elements;return n[0]=i[0],n[1]=i[1],n[2]=i[2],n[3]=i[3],n[4]=i[4],n[5]=i[5],n[6]=i[6],n[7]=i[7],n[8]=i[8],n[9]=i[9],n[10]=i[10],n[11]=i[11],n[12]=i[12],n[13]=i[13],n[14]=i[14],n[15]=i[15],this}copyPosition(e){const n=this.elements,i=e.elements;return n[12]=i[12],n[13]=i[13],n[14]=i[14],this}setFromMatrix3(e){const n=e.elements;return this.set(n[0],n[3],n[6],0,n[1],n[4],n[7],0,n[2],n[5],n[8],0,0,0,0,1),this}extractBasis(e,n,i){return this.determinant()===0?(e.set(1,0,0),n.set(0,1,0),i.set(0,0,1),this):(e.setFromMatrixColumn(this,0),n.setFromMatrixColumn(this,1),i.setFromMatrixColumn(this,2),this)}makeBasis(e,n,i){return this.set(e.x,n.x,i.x,0,e.y,n.y,i.y,0,e.z,n.z,i.z,0,0,0,0,1),this}extractRotation(e){if(e.determinant()===0)return this.identity();const n=this.elements,i=e.elements,s=1/Gs.setFromMatrixColumn(e,0).length(),r=1/Gs.setFromMatrixColumn(e,1).length(),o=1/Gs.setFromMatrixColumn(e,2).length();return n[0]=i[0]*s,n[1]=i[1]*s,n[2]=i[2]*s,n[3]=0,n[4]=i[4]*r,n[5]=i[5]*r,n[6]=i[6]*r,n[7]=0,n[8]=i[8]*o,n[9]=i[9]*o,n[10]=i[10]*o,n[11]=0,n[12]=0,n[13]=0,n[14]=0,n[15]=1,this}makeRotationFromEuler(e){const n=this.elements,i=e.x,s=e.y,r=e.z,o=Math.cos(i),a=Math.sin(i),l=Math.cos(s),c=Math.sin(s),u=Math.cos(r),f=Math.sin(r);if(e.order==="XYZ"){const d=o*u,p=o*f,g=a*u,M=a*f;n[0]=l*u,n[4]=-l*f,n[8]=c,n[1]=p+g*c,n[5]=d-M*c,n[9]=-a*l,n[2]=M-d*c,n[6]=g+p*c,n[10]=o*l}else if(e.order==="YXZ"){const d=l*u,p=l*f,g=c*u,M=c*f;n[0]=d+M*a,n[4]=g*a-p,n[8]=o*c,n[1]=o*f,n[5]=o*u,n[9]=-a,n[2]=p*a-g,n[6]=M+d*a,n[10]=o*l}else if(e.order==="ZXY"){const d=l*u,p=l*f,g=c*u,M=c*f;n[0]=d-M*a,n[4]=-o*f,n[8]=g+p*a,n[1]=p+g*a,n[5]=o*u,n[9]=M-d*a,n[2]=-o*c,n[6]=a,n[10]=o*l}else if(e.order==="ZYX"){const d=o*u,p=o*f,g=a*u,M=a*f;n[0]=l*u,n[4]=g*c-p,n[8]=d*c+M,n[1]=l*f,n[5]=M*c+d,n[9]=p*c-g,n[2]=-c,n[6]=a*l,n[10]=o*l}else if(e.order==="YZX"){const d=o*l,p=o*c,g=a*l,M=a*c;n[0]=l*u,n[4]=M-d*f,n[8]=g*f+p,n[1]=f,n[5]=o*u,n[9]=-a*u,n[2]=-c*u,n[6]=p*f+g,n[10]=d-M*f}else if(e.order==="XZY"){const d=o*l,p=o*c,g=a*l,M=a*c;n[0]=l*u,n[4]=-f,n[8]=c*u,n[1]=d*f+M,n[5]=o*u,n[9]=p*f-g,n[2]=g*f-p,n[6]=a*u,n[10]=M*f+d}return n[3]=0,n[7]=0,n[11]=0,n[12]=0,n[13]=0,n[14]=0,n[15]=1,this}makeRotationFromQuaternion(e){return this.compose(AM,e,wM)}lookAt(e,n,i){const s=this.elements;return bn.subVectors(e,n),bn.lengthSq()===0&&(bn.z=1),bn.normalize(),$i.crossVectors(i,bn),$i.lengthSq()===0&&(Math.abs(i.z)===1?bn.x+=1e-4:bn.z+=1e-4,bn.normalize(),$i.crossVectors(i,bn)),$i.normalize(),Lo.crossVectors(bn,$i),s[0]=$i.x,s[4]=Lo.x,s[8]=bn.x,s[1]=$i.y,s[5]=Lo.y,s[9]=bn.y,s[2]=$i.z,s[6]=Lo.z,s[10]=bn.z,this}multiply(e){return this.multiplyMatrices(this,e)}premultiply(e){return this.multiplyMatrices(e,this)}multiplyMatrices(e,n){const i=e.elements,s=n.elements,r=this.elements,o=i[0],a=i[4],l=i[8],c=i[12],u=i[1],f=i[5],d=i[9],p=i[13],g=i[2],M=i[6],_=i[10],m=i[14],v=i[3],w=i[7],b=i[11],L=i[15],C=s[0],T=s[4],x=s[8],E=s[12],V=s[1],D=s[5],F=s[9],Z=s[13],ee=s[2],G=s[6],q=s[10],k=s[14],I=s[3],R=s[7],re=s[11],Me=s[15];return r[0]=o*C+a*V+l*ee+c*I,r[4]=o*T+a*D+l*G+c*R,r[8]=o*x+a*F+l*q+c*re,r[12]=o*E+a*Z+l*k+c*Me,r[1]=u*C+f*V+d*ee+p*I,r[5]=u*T+f*D+d*G+p*R,r[9]=u*x+f*F+d*q+p*re,r[13]=u*E+f*Z+d*k+p*Me,r[2]=g*C+M*V+_*ee+m*I,r[6]=g*T+M*D+_*G+m*R,r[10]=g*x+M*F+_*q+m*re,r[14]=g*E+M*Z+_*k+m*Me,r[3]=v*C+w*V+b*ee+L*I,r[7]=v*T+w*D+b*G+L*R,r[11]=v*x+w*F+b*q+L*re,r[15]=v*E+w*Z+b*k+L*Me,this}multiplyScalar(e){const n=this.elements;return n[0]*=e,n[4]*=e,n[8]*=e,n[12]*=e,n[1]*=e,n[5]*=e,n[9]*=e,n[13]*=e,n[2]*=e,n[6]*=e,n[10]*=e,n[14]*=e,n[3]*=e,n[7]*=e,n[11]*=e,n[15]*=e,this}determinant(){const e=this.elements,n=e[0],i=e[4],s=e[8],r=e[12],o=e[1],a=e[5],l=e[9],c=e[13],u=e[2],f=e[6],d=e[10],p=e[14],g=e[3],M=e[7],_=e[11],m=e[15],v=l*p-c*d,w=a*p-c*f,b=a*d-l*f,L=o*p-c*u,C=o*d-l*u,T=o*f-a*u;return n*(M*v-_*w+m*b)-i*(g*v-_*L+m*C)+s*(g*w-M*L+m*T)-r*(g*b-M*C+_*T)}transpose(){const e=this.elements;let n;return n=e[1],e[1]=e[4],e[4]=n,n=e[2],e[2]=e[8],e[8]=n,n=e[6],e[6]=e[9],e[9]=n,n=e[3],e[3]=e[12],e[12]=n,n=e[7],e[7]=e[13],e[13]=n,n=e[11],e[11]=e[14],e[14]=n,this}setPosition(e,n,i){const s=this.elements;return e.isVector3?(s[12]=e.x,s[13]=e.y,s[14]=e.z):(s[12]=e,s[13]=n,s[14]=i),this}invert(){const e=this.elements,n=e[0],i=e[1],s=e[2],r=e[3],o=e[4],a=e[5],l=e[6],c=e[7],u=e[8],f=e[9],d=e[10],p=e[11],g=e[12],M=e[13],_=e[14],m=e[15],v=n*a-i*o,w=n*l-s*o,b=n*c-r*o,L=i*l-s*a,C=i*c-r*a,T=s*c-r*l,x=u*M-f*g,E=u*_-d*g,V=u*m-p*g,D=f*_-d*M,F=f*m-p*M,Z=d*m-p*_,ee=v*Z-w*F+b*D+L*V-C*E+T*x;if(ee===0)return this.set(0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0);const G=1/ee;return e[0]=(a*Z-l*F+c*D)*G,e[1]=(s*F-i*Z-r*D)*G,e[2]=(M*T-_*C+m*L)*G,e[3]=(d*C-f*T-p*L)*G,e[4]=(l*V-o*Z-c*E)*G,e[5]=(n*Z-s*V+r*E)*G,e[6]=(_*b-g*T-m*w)*G,e[7]=(u*T-d*b+p*w)*G,e[8]=(o*F-a*V+c*x)*G,e[9]=(i*V-n*F-r*x)*G,e[10]=(g*C-M*b+m*v)*G,e[11]=(f*b-u*C-p*v)*G,e[12]=(a*E-o*D-l*x)*G,e[13]=(n*D-i*E+s*x)*G,e[14]=(M*w-g*L-_*v)*G,e[15]=(u*L-f*w+d*v)*G,this}scale(e){const n=this.elements,i=e.x,s=e.y,r=e.z;return n[0]*=i,n[4]*=s,n[8]*=r,n[1]*=i,n[5]*=s,n[9]*=r,n[2]*=i,n[6]*=s,n[10]*=r,n[3]*=i,n[7]*=s,n[11]*=r,this}getMaxScaleOnAxis(){const e=this.elements,n=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],i=e[4]*e[4]+e[5]*e[5]+e[6]*e[6],s=e[8]*e[8]+e[9]*e[9]+e[10]*e[10];return Math.sqrt(Math.max(n,i,s))}makeTranslation(e,n,i){return e.isVector3?this.set(1,0,0,e.x,0,1,0,e.y,0,0,1,e.z,0,0,0,1):this.set(1,0,0,e,0,1,0,n,0,0,1,i,0,0,0,1),this}makeRotationX(e){const n=Math.cos(e),i=Math.sin(e);return this.set(1,0,0,0,0,n,-i,0,0,i,n,0,0,0,0,1),this}makeRotationY(e){const n=Math.cos(e),i=Math.sin(e);return this.set(n,0,i,0,0,1,0,0,-i,0,n,0,0,0,0,1),this}makeRotationZ(e){const n=Math.cos(e),i=Math.sin(e);return this.set(n,-i,0,0,i,n,0,0,0,0,1,0,0,0,0,1),this}makeRotationAxis(e,n){const i=Math.cos(n),s=Math.sin(n),r=1-i,o=e.x,a=e.y,l=e.z,c=r*o,u=r*a;return this.set(c*o+i,c*a-s*l,c*l+s*a,0,c*a+s*l,u*a+i,u*l-s*o,0,c*l-s*a,u*l+s*o,r*l*l+i,0,0,0,0,1),this}makeScale(e,n,i){return this.set(e,0,0,0,0,n,0,0,0,0,i,0,0,0,0,1),this}makeShear(e,n,i,s,r,o){return this.set(1,i,r,0,e,1,o,0,n,s,1,0,0,0,0,1),this}compose(e,n,i){const s=this.elements,r=n._x,o=n._y,a=n._z,l=n._w,c=r+r,u=o+o,f=a+a,d=r*c,p=r*u,g=r*f,M=o*u,_=o*f,m=a*f,v=l*c,w=l*u,b=l*f,L=i.x,C=i.y,T=i.z;return s[0]=(1-(M+m))*L,s[1]=(p+b)*L,s[2]=(g-w)*L,s[3]=0,s[4]=(p-b)*C,s[5]=(1-(d+m))*C,s[6]=(_+v)*C,s[7]=0,s[8]=(g+w)*T,s[9]=(_-v)*T,s[10]=(1-(d+M))*T,s[11]=0,s[12]=e.x,s[13]=e.y,s[14]=e.z,s[15]=1,this}decompose(e,n,i){const s=this.elements;e.x=s[12],e.y=s[13],e.z=s[14];const r=this.determinant();if(r===0)return i.set(1,1,1),n.identity(),this;let o=Gs.set(s[0],s[1],s[2]).length();const a=Gs.set(s[4],s[5],s[6]).length(),l=Gs.set(s[8],s[9],s[10]).length();r<0&&(o=-o),Nn.copy(this);const c=1/o,u=1/a,f=1/l;return Nn.elements[0]*=c,Nn.elements[1]*=c,Nn.elements[2]*=c,Nn.elements[4]*=u,Nn.elements[5]*=u,Nn.elements[6]*=u,Nn.elements[8]*=f,Nn.elements[9]*=f,Nn.elements[10]*=f,n.setFromRotationMatrix(Nn),i.x=o,i.y=a,i.z=l,this}makePerspective(e,n,i,s,r,o,a=oi,l=!1){const c=this.elements,u=2*r/(n-e),f=2*r/(i-s),d=(n+e)/(n-e),p=(i+s)/(i-s);let g,M;if(l)g=r/(o-r),M=o*r/(o-r);else if(a===oi)g=-(o+r)/(o-r),M=-2*o*r/(o-r);else if(a===go)g=-o/(o-r),M=-o*r/(o-r);else throw new Error("THREE.Matrix4.makePerspective(): Invalid coordinate system: "+a);return c[0]=u,c[4]=0,c[8]=d,c[12]=0,c[1]=0,c[5]=f,c[9]=p,c[13]=0,c[2]=0,c[6]=0,c[10]=g,c[14]=M,c[3]=0,c[7]=0,c[11]=-1,c[15]=0,this}makeOrthographic(e,n,i,s,r,o,a=oi,l=!1){const c=this.elements,u=2/(n-e),f=2/(i-s),d=-(n+e)/(n-e),p=-(i+s)/(i-s);let g,M;if(l)g=1/(o-r),M=o/(o-r);else if(a===oi)g=-2/(o-r),M=-(o+r)/(o-r);else if(a===go)g=-1/(o-r),M=-r/(o-r);else throw new Error("THREE.Matrix4.makeOrthographic(): Invalid coordinate system: "+a);return c[0]=u,c[4]=0,c[8]=0,c[12]=d,c[1]=0,c[5]=f,c[9]=0,c[13]=p,c[2]=0,c[6]=0,c[10]=g,c[14]=M,c[3]=0,c[7]=0,c[11]=0,c[15]=1,this}equals(e){const n=this.elements,i=e.elements;for(let s=0;s<16;s++)if(n[s]!==i[s])return!1;return!0}fromArray(e,n=0){for(let i=0;i<16;i++)this.elements[i]=e[i+n];return this}toArray(e=[],n=0){const i=this.elements;return e[n]=i[0],e[n+1]=i[1],e[n+2]=i[2],e[n+3]=i[3],e[n+4]=i[4],e[n+5]=i[5],e[n+6]=i[6],e[n+7]=i[7],e[n+8]=i[8],e[n+9]=i[9],e[n+10]=i[10],e[n+11]=i[11],e[n+12]=i[12],e[n+13]=i[13],e[n+14]=i[14],e[n+15]=i[15],e}};Aa.prototype.isMatrix4=!0;let $t=Aa;const Gs=new te,Nn=new $t,AM=new te(0,0,0),wM=new te(1,1,1),$i=new te,Lo=new te,bn=new te,Df=new $t,Nf=new Ar;class ls{constructor(e=0,n=0,i=0,s=ls.DEFAULT_ORDER){this.isEuler=!0,this._x=e,this._y=n,this._z=i,this._order=s}get x(){return this._x}set x(e){this._x=e,this._onChangeCallback()}get y(){return this._y}set y(e){this._y=e,this._onChangeCallback()}get z(){return this._z}set z(e){this._z=e,this._onChangeCallback()}get order(){return this._order}set order(e){this._order=e,this._onChangeCallback()}set(e,n,i,s=this._order){return this._x=e,this._y=n,this._z=i,this._order=s,this._onChangeCallback(),this}clone(){return new this.constructor(this._x,this._y,this._z,this._order)}copy(e){return this._x=e._x,this._y=e._y,this._z=e._z,this._order=e._order,this._onChangeCallback(),this}setFromRotationMatrix(e,n=this._order,i=!0){const s=e.elements,r=s[0],o=s[4],a=s[8],l=s[1],c=s[5],u=s[9],f=s[2],d=s[6],p=s[10];switch(n){case"XYZ":this._y=Math.asin(ft(a,-1,1)),Math.abs(a)<.9999999?(this._x=Math.atan2(-u,p),this._z=Math.atan2(-o,r)):(this._x=Math.atan2(d,c),this._z=0);break;case"YXZ":this._x=Math.asin(-ft(u,-1,1)),Math.abs(u)<.9999999?(this._y=Math.atan2(a,p),this._z=Math.atan2(l,c)):(this._y=Math.atan2(-f,r),this._z=0);break;case"ZXY":this._x=Math.asin(ft(d,-1,1)),Math.abs(d)<.9999999?(this._y=Math.atan2(-f,p),this._z=Math.atan2(-o,c)):(this._y=0,this._z=Math.atan2(l,r));break;case"ZYX":this._y=Math.asin(-ft(f,-1,1)),Math.abs(f)<.9999999?(this._x=Math.atan2(d,p),this._z=Math.atan2(l,r)):(this._x=0,this._z=Math.atan2(-o,c));break;case"YZX":this._z=Math.asin(ft(l,-1,1)),Math.abs(l)<.9999999?(this._x=Math.atan2(-u,c),this._y=Math.atan2(-f,r)):(this._x=0,this._y=Math.atan2(a,p));break;case"XZY":this._z=Math.asin(-ft(o,-1,1)),Math.abs(o)<.9999999?(this._x=Math.atan2(d,c),this._y=Math.atan2(a,r)):(this._x=Math.atan2(-u,p),this._y=0);break;default:tt("Euler: .setFromRotationMatrix() encountered an unknown order: "+n)}return this._order=n,i===!0&&this._onChangeCallback(),this}setFromQuaternion(e,n,i){return Df.makeRotationFromQuaternion(e),this.setFromRotationMatrix(Df,n,i)}setFromVector3(e,n=this._order){return this.set(e.x,e.y,e.z,n)}reorder(e){return Nf.setFromEuler(this),this.setFromQuaternion(Nf,e)}equals(e){return e._x===this._x&&e._y===this._y&&e._z===this._z&&e._order===this._order}fromArray(e){return this._x=e[0],this._y=e[1],this._z=e[2],e[3]!==void 0&&(this._order=e[3]),this._onChangeCallback(),this}toArray(e=[],n=0){return e[n]=this._x,e[n+1]=this._y,e[n+2]=this._z,e[n+3]=this._order,e}_onChange(e){return this._onChangeCallback=e,this}_onChangeCallback(){}*[Symbol.iterator](){yield this._x,yield this._y,yield this._z,yield this._order}}ls.DEFAULT_ORDER="XYZ";class Lm{constructor(){this.mask=1}set(e){this.mask=(1<<e|0)>>>0}enable(e){this.mask|=1<<e|0}enableAll(){this.mask=-1}toggle(e){this.mask^=1<<e|0}disable(e){this.mask&=~(1<<e|0)}disableAll(){this.mask=0}test(e){return(this.mask&e.mask)!==0}isEnabled(e){return(this.mask&(1<<e|0))!==0}}let CM=0;const Uf=new te,Hs=new Ar,gi=new $t,Do=new te,Dr=new te,RM=new te,PM=new Ar,Ff=new te(1,0,0),Of=new te(0,1,0),Bf=new te(0,0,1),kf={type:"added"},IM={type:"removed"},Ws={type:"childadded",child:null},Al={type:"childremoved",child:null};class cn extends Us{constructor(){super(),this.isObject3D=!0,Object.defineProperty(this,"id",{value:CM++}),this.uuid=Tr(),this.name="",this.type="Object3D",this.parent=null,this.children=[],this.up=cn.DEFAULT_UP.clone();const e=new te,n=new ls,i=new Ar,s=new te(1,1,1);function r(){i.setFromEuler(n,!1)}function o(){n.setFromQuaternion(i,void 0,!1)}n._onChange(r),i._onChange(o),Object.defineProperties(this,{position:{configurable:!0,enumerable:!0,value:e},rotation:{configurable:!0,enumerable:!0,value:n},quaternion:{configurable:!0,enumerable:!0,value:i},scale:{configurable:!0,enumerable:!0,value:s},modelViewMatrix:{value:new $t},normalMatrix:{value:new ot}}),this.matrix=new $t,this.matrixWorld=new $t,this.matrixAutoUpdate=cn.DEFAULT_MATRIX_AUTO_UPDATE,this.matrixWorldAutoUpdate=cn.DEFAULT_MATRIX_WORLD_AUTO_UPDATE,this.matrixWorldNeedsUpdate=!1,this.layers=new Lm,this.visible=!0,this.castShadow=!1,this.receiveShadow=!1,this.frustumCulled=!0,this.renderOrder=0,this.animations=[],this.customDepthMaterial=void 0,this.customDistanceMaterial=void 0,this.static=!1,this.userData={},this.pivot=null}onBeforeShadow(){}onAfterShadow(){}onBeforeRender(){}onAfterRender(){}applyMatrix4(e){this.matrixAutoUpdate&&this.updateMatrix(),this.matrix.premultiply(e),this.matrix.decompose(this.position,this.quaternion,this.scale)}applyQuaternion(e){return this.quaternion.premultiply(e),this}setRotationFromAxisAngle(e,n){this.quaternion.setFromAxisAngle(e,n)}setRotationFromEuler(e){this.quaternion.setFromEuler(e,!0)}setRotationFromMatrix(e){this.quaternion.setFromRotationMatrix(e)}setRotationFromQuaternion(e){this.quaternion.copy(e)}rotateOnAxis(e,n){return Hs.setFromAxisAngle(e,n),this.quaternion.multiply(Hs),this}rotateOnWorldAxis(e,n){return Hs.setFromAxisAngle(e,n),this.quaternion.premultiply(Hs),this}rotateX(e){return this.rotateOnAxis(Ff,e)}rotateY(e){return this.rotateOnAxis(Of,e)}rotateZ(e){return this.rotateOnAxis(Bf,e)}translateOnAxis(e,n){return Uf.copy(e).applyQuaternion(this.quaternion),this.position.add(Uf.multiplyScalar(n)),this}translateX(e){return this.translateOnAxis(Ff,e)}translateY(e){return this.translateOnAxis(Of,e)}translateZ(e){return this.translateOnAxis(Bf,e)}localToWorld(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(this.matrixWorld)}worldToLocal(e){return this.updateWorldMatrix(!0,!1),e.applyMatrix4(gi.copy(this.matrixWorld).invert())}lookAt(e,n,i){e.isVector3?Do.copy(e):Do.set(e,n,i);const s=this.parent;this.updateWorldMatrix(!0,!1),Dr.setFromMatrixPosition(this.matrixWorld),this.isCamera||this.isLight?gi.lookAt(Dr,Do,this.up):gi.lookAt(Do,Dr,this.up),this.quaternion.setFromRotationMatrix(gi),s&&(gi.extractRotation(s.matrixWorld),Hs.setFromRotationMatrix(gi),this.quaternion.premultiply(Hs.invert()))}add(e){if(arguments.length>1){for(let n=0;n<arguments.length;n++)this.add(arguments[n]);return this}return e===this?(gt("Object3D.add: object can't be added as a child of itself.",e),this):(e&&e.isObject3D?(e.removeFromParent(),e.parent=this,this.children.push(e),e.dispatchEvent(kf),Ws.child=e,this.dispatchEvent(Ws),Ws.child=null):gt("Object3D.add: object not an instance of THREE.Object3D.",e),this)}remove(e){if(arguments.length>1){for(let i=0;i<arguments.length;i++)this.remove(arguments[i]);return this}const n=this.children.indexOf(e);return n!==-1&&(e.parent=null,this.children.splice(n,1),e.dispatchEvent(IM),Al.child=e,this.dispatchEvent(Al),Al.child=null),this}removeFromParent(){const e=this.parent;return e!==null&&e.remove(this),this}clear(){return this.remove(...this.children)}attach(e){return this.updateWorldMatrix(!0,!1),gi.copy(this.matrixWorld).invert(),e.parent!==null&&(e.parent.updateWorldMatrix(!0,!1),gi.multiply(e.parent.matrixWorld)),e.applyMatrix4(gi),e.removeFromParent(),e.parent=this,this.children.push(e),e.updateWorldMatrix(!1,!0),e.dispatchEvent(kf),Ws.child=e,this.dispatchEvent(Ws),Ws.child=null,this}getObjectById(e){return this.getObjectByProperty("id",e)}getObjectByName(e){return this.getObjectByProperty("name",e)}getObjectByProperty(e,n){if(this[e]===n)return this;for(let i=0,s=this.children.length;i<s;i++){const o=this.children[i].getObjectByProperty(e,n);if(o!==void 0)return o}}getObjectsByProperty(e,n,i=[]){this[e]===n&&i.push(this);const s=this.children;for(let r=0,o=s.length;r<o;r++)s[r].getObjectsByProperty(e,n,i);return i}getWorldPosition(e){return this.updateWorldMatrix(!0,!1),e.setFromMatrixPosition(this.matrixWorld)}getWorldQuaternion(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(Dr,e,RM),e}getWorldScale(e){return this.updateWorldMatrix(!0,!1),this.matrixWorld.decompose(Dr,PM,e),e}getWorldDirection(e){this.updateWorldMatrix(!0,!1);const n=this.matrixWorld.elements;return e.set(n[8],n[9],n[10]).normalize()}raycast(){}traverse(e){e(this);const n=this.children;for(let i=0,s=n.length;i<s;i++)n[i].traverse(e)}traverseVisible(e){if(this.visible===!1)return;e(this);const n=this.children;for(let i=0,s=n.length;i<s;i++)n[i].traverseVisible(e)}traverseAncestors(e){const n=this.parent;n!==null&&(e(n),n.traverseAncestors(e))}updateMatrix(){this.matrix.compose(this.position,this.quaternion,this.scale);const e=this.pivot;if(e!==null){const n=e.x,i=e.y,s=e.z,r=this.matrix.elements;r[12]+=n-r[0]*n-r[4]*i-r[8]*s,r[13]+=i-r[1]*n-r[5]*i-r[9]*s,r[14]+=s-r[2]*n-r[6]*i-r[10]*s}this.matrixWorldNeedsUpdate=!0}updateMatrixWorld(e){this.matrixAutoUpdate&&this.updateMatrix(),(this.matrixWorldNeedsUpdate||e)&&(this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),this.matrixWorldNeedsUpdate=!1,e=!0);const n=this.children;for(let i=0,s=n.length;i<s;i++)n[i].updateMatrixWorld(e)}updateWorldMatrix(e,n){const i=this.parent;if(e===!0&&i!==null&&i.updateWorldMatrix(!0,!1),this.matrixAutoUpdate&&this.updateMatrix(),this.matrixWorldAutoUpdate===!0&&(this.parent===null?this.matrixWorld.copy(this.matrix):this.matrixWorld.multiplyMatrices(this.parent.matrixWorld,this.matrix)),n===!0){const s=this.children;for(let r=0,o=s.length;r<o;r++)s[r].updateWorldMatrix(!1,!0)}}toJSON(e){const n=e===void 0||typeof e=="string",i={};n&&(e={geometries:{},materials:{},textures:{},images:{},shapes:{},skeletons:{},animations:{},nodes:{}},i.metadata={version:4.7,type:"Object",generator:"Object3D.toJSON"});const s={};s.uuid=this.uuid,s.type=this.type,this.name!==""&&(s.name=this.name),this.castShadow===!0&&(s.castShadow=!0),this.receiveShadow===!0&&(s.receiveShadow=!0),this.visible===!1&&(s.visible=!1),this.frustumCulled===!1&&(s.frustumCulled=!1),this.renderOrder!==0&&(s.renderOrder=this.renderOrder),this.static!==!1&&(s.static=this.static),Object.keys(this.userData).length>0&&(s.userData=this.userData),s.layers=this.layers.mask,s.matrix=this.matrix.toArray(),s.up=this.up.toArray(),this.pivot!==null&&(s.pivot=this.pivot.toArray()),this.matrixAutoUpdate===!1&&(s.matrixAutoUpdate=!1),this.morphTargetDictionary!==void 0&&(s.morphTargetDictionary=Object.assign({},this.morphTargetDictionary)),this.morphTargetInfluences!==void 0&&(s.morphTargetInfluences=this.morphTargetInfluences.slice()),this.isInstancedMesh&&(s.type="InstancedMesh",s.count=this.count,s.instanceMatrix=this.instanceMatrix.toJSON(),this.instanceColor!==null&&(s.instanceColor=this.instanceColor.toJSON())),this.isBatchedMesh&&(s.type="BatchedMesh",s.perObjectFrustumCulled=this.perObjectFrustumCulled,s.sortObjects=this.sortObjects,s.drawRanges=this._drawRanges,s.reservedRanges=this._reservedRanges,s.geometryInfo=this._geometryInfo.map(a=>({...a,boundingBox:a.boundingBox?a.boundingBox.toJSON():void 0,boundingSphere:a.boundingSphere?a.boundingSphere.toJSON():void 0})),s.instanceInfo=this._instanceInfo.map(a=>({...a})),s.availableInstanceIds=this._availableInstanceIds.slice(),s.availableGeometryIds=this._availableGeometryIds.slice(),s.nextIndexStart=this._nextIndexStart,s.nextVertexStart=this._nextVertexStart,s.geometryCount=this._geometryCount,s.maxInstanceCount=this._maxInstanceCount,s.maxVertexCount=this._maxVertexCount,s.maxIndexCount=this._maxIndexCount,s.geometryInitialized=this._geometryInitialized,s.matricesTexture=this._matricesTexture.toJSON(e),s.indirectTexture=this._indirectTexture.toJSON(e),this._colorsTexture!==null&&(s.colorsTexture=this._colorsTexture.toJSON(e)),this.boundingSphere!==null&&(s.boundingSphere=this.boundingSphere.toJSON()),this.boundingBox!==null&&(s.boundingBox=this.boundingBox.toJSON()));function r(a,l){return a[l.uuid]===void 0&&(a[l.uuid]=l.toJSON(e)),l.uuid}if(this.isScene)this.background&&(this.background.isColor?s.background=this.background.toJSON():this.background.isTexture&&(s.background=this.background.toJSON(e).uuid)),this.environment&&this.environment.isTexture&&this.environment.isRenderTargetTexture!==!0&&(s.environment=this.environment.toJSON(e).uuid);else if(this.isMesh||this.isLine||this.isPoints){s.geometry=r(e.geometries,this.geometry);const a=this.geometry.parameters;if(a!==void 0&&a.shapes!==void 0){const l=a.shapes;if(Array.isArray(l))for(let c=0,u=l.length;c<u;c++){const f=l[c];r(e.shapes,f)}else r(e.shapes,l)}}if(this.isSkinnedMesh&&(s.bindMode=this.bindMode,s.bindMatrix=this.bindMatrix.toArray(),this.skeleton!==void 0&&(r(e.skeletons,this.skeleton),s.skeleton=this.skeleton.uuid)),this.material!==void 0)if(Array.isArray(this.material)){const a=[];for(let l=0,c=this.material.length;l<c;l++)a.push(r(e.materials,this.material[l]));s.material=a}else s.material=r(e.materials,this.material);if(this.children.length>0){s.children=[];for(let a=0;a<this.children.length;a++)s.children.push(this.children[a].toJSON(e).object)}if(this.animations.length>0){s.animations=[];for(let a=0;a<this.animations.length;a++){const l=this.animations[a];s.animations.push(r(e.animations,l))}}if(n){const a=o(e.geometries),l=o(e.materials),c=o(e.textures),u=o(e.images),f=o(e.shapes),d=o(e.skeletons),p=o(e.animations),g=o(e.nodes);a.length>0&&(i.geometries=a),l.length>0&&(i.materials=l),c.length>0&&(i.textures=c),u.length>0&&(i.images=u),f.length>0&&(i.shapes=f),d.length>0&&(i.skeletons=d),p.length>0&&(i.animations=p),g.length>0&&(i.nodes=g)}return i.object=s,i;function o(a){const l=[];for(const c in a){const u=a[c];delete u.metadata,l.push(u)}return l}}clone(e){return new this.constructor().copy(this,e)}copy(e,n=!0){if(this.name=e.name,this.up.copy(e.up),this.position.copy(e.position),this.rotation.order=e.rotation.order,this.quaternion.copy(e.quaternion),this.scale.copy(e.scale),this.pivot=e.pivot!==null?e.pivot.clone():null,this.matrix.copy(e.matrix),this.matrixWorld.copy(e.matrixWorld),this.matrixAutoUpdate=e.matrixAutoUpdate,this.matrixWorldAutoUpdate=e.matrixWorldAutoUpdate,this.matrixWorldNeedsUpdate=e.matrixWorldNeedsUpdate,this.layers.mask=e.layers.mask,this.visible=e.visible,this.castShadow=e.castShadow,this.receiveShadow=e.receiveShadow,this.frustumCulled=e.frustumCulled,this.renderOrder=e.renderOrder,this.static=e.static,this.animations=e.animations.slice(),this.userData=JSON.parse(JSON.stringify(e.userData)),n===!0)for(let i=0;i<e.children.length;i++){const s=e.children[i];this.add(s.clone())}return this}}cn.DEFAULT_UP=new te(0,1,0);cn.DEFAULT_MATRIX_AUTO_UPDATE=!0;cn.DEFAULT_MATRIX_WORLD_AUTO_UPDATE=!0;class Hr extends cn{constructor(){super(),this.isGroup=!0,this.type="Group"}}const LM={type:"move"};class wl{constructor(){this._targetRay=null,this._grip=null,this._hand=null}getHandSpace(){return this._hand===null&&(this._hand=new Hr,this._hand.matrixAutoUpdate=!1,this._hand.visible=!1,this._hand.joints={},this._hand.inputState={pinching:!1}),this._hand}getTargetRaySpace(){return this._targetRay===null&&(this._targetRay=new Hr,this._targetRay.matrixAutoUpdate=!1,this._targetRay.visible=!1,this._targetRay.hasLinearVelocity=!1,this._targetRay.linearVelocity=new te,this._targetRay.hasAngularVelocity=!1,this._targetRay.angularVelocity=new te),this._targetRay}getGripSpace(){return this._grip===null&&(this._grip=new Hr,this._grip.matrixAutoUpdate=!1,this._grip.visible=!1,this._grip.hasLinearVelocity=!1,this._grip.linearVelocity=new te,this._grip.hasAngularVelocity=!1,this._grip.angularVelocity=new te,this._grip.eventsEnabled=!1),this._grip}dispatchEvent(e){return this._targetRay!==null&&this._targetRay.dispatchEvent(e),this._grip!==null&&this._grip.dispatchEvent(e),this._hand!==null&&this._hand.dispatchEvent(e),this}connect(e){if(e&&e.hand){const n=this._hand;if(n)for(const i of e.hand.values())this._getHandJoint(n,i)}return this.dispatchEvent({type:"connected",data:e}),this}disconnect(e){return this.dispatchEvent({type:"disconnected",data:e}),this._targetRay!==null&&(this._targetRay.visible=!1),this._grip!==null&&(this._grip.visible=!1),this._hand!==null&&(this._hand.visible=!1),this}update(e,n,i){let s=null,r=null,o=null;const a=this._targetRay,l=this._grip,c=this._hand;if(e&&n.session.visibilityState!=="visible-blurred"){if(c&&e.hand){o=!0;for(const M of e.hand.values()){const _=n.getJointPose(M,i),m=this._getHandJoint(c,M);_!==null&&(m.matrix.fromArray(_.transform.matrix),m.matrix.decompose(m.position,m.rotation,m.scale),m.matrixWorldNeedsUpdate=!0,m.jointRadius=_.radius),m.visible=_!==null}const u=c.joints["index-finger-tip"],f=c.joints["thumb-tip"],d=u.position.distanceTo(f.position),p=.02,g=.005;c.inputState.pinching&&d>p+g?(c.inputState.pinching=!1,this.dispatchEvent({type:"pinchend",handedness:e.handedness,target:this})):!c.inputState.pinching&&d<=p-g&&(c.inputState.pinching=!0,this.dispatchEvent({type:"pinchstart",handedness:e.handedness,target:this}))}else l!==null&&e.gripSpace&&(r=n.getPose(e.gripSpace,i),r!==null&&(l.matrix.fromArray(r.transform.matrix),l.matrix.decompose(l.position,l.rotation,l.scale),l.matrixWorldNeedsUpdate=!0,r.linearVelocity?(l.hasLinearVelocity=!0,l.linearVelocity.copy(r.linearVelocity)):l.hasLinearVelocity=!1,r.angularVelocity?(l.hasAngularVelocity=!0,l.angularVelocity.copy(r.angularVelocity)):l.hasAngularVelocity=!1,l.eventsEnabled&&l.dispatchEvent({type:"gripUpdated",data:e,target:this})));a!==null&&(s=n.getPose(e.targetRaySpace,i),s===null&&r!==null&&(s=r),s!==null&&(a.matrix.fromArray(s.transform.matrix),a.matrix.decompose(a.position,a.rotation,a.scale),a.matrixWorldNeedsUpdate=!0,s.linearVelocity?(a.hasLinearVelocity=!0,a.linearVelocity.copy(s.linearVelocity)):a.hasLinearVelocity=!1,s.angularVelocity?(a.hasAngularVelocity=!0,a.angularVelocity.copy(s.angularVelocity)):a.hasAngularVelocity=!1,this.dispatchEvent(LM)))}return a!==null&&(a.visible=s!==null),l!==null&&(l.visible=r!==null),c!==null&&(c.visible=o!==null),this}_getHandJoint(e,n){if(e.joints[n.jointName]===void 0){const i=new Hr;i.matrixAutoUpdate=!1,i.visible=!1,e.joints[n.jointName]=i,e.add(i)}return e.joints[n.jointName]}}const Dm={aliceblue:15792383,antiquewhite:16444375,aqua:65535,aquamarine:8388564,azure:15794175,beige:16119260,bisque:16770244,black:0,blanchedalmond:16772045,blue:255,blueviolet:9055202,brown:10824234,burlywood:14596231,cadetblue:6266528,chartreuse:8388352,chocolate:13789470,coral:16744272,cornflowerblue:6591981,cornsilk:16775388,crimson:14423100,cyan:65535,darkblue:139,darkcyan:35723,darkgoldenrod:12092939,darkgray:11119017,darkgreen:25600,darkgrey:11119017,darkkhaki:12433259,darkmagenta:9109643,darkolivegreen:5597999,darkorange:16747520,darkorchid:10040012,darkred:9109504,darksalmon:15308410,darkseagreen:9419919,darkslateblue:4734347,darkslategray:3100495,darkslategrey:3100495,darkturquoise:52945,darkviolet:9699539,deeppink:16716947,deepskyblue:49151,dimgray:6908265,dimgrey:6908265,dodgerblue:2003199,firebrick:11674146,floralwhite:16775920,forestgreen:2263842,fuchsia:16711935,gainsboro:14474460,ghostwhite:16316671,gold:16766720,goldenrod:14329120,gray:8421504,green:32768,greenyellow:11403055,grey:8421504,honeydew:15794160,hotpink:16738740,indianred:13458524,indigo:4915330,ivory:16777200,khaki:15787660,lavender:15132410,lavenderblush:16773365,lawngreen:8190976,lemonchiffon:16775885,lightblue:11393254,lightcoral:15761536,lightcyan:14745599,lightgoldenrodyellow:16448210,lightgray:13882323,lightgreen:9498256,lightgrey:13882323,lightpink:16758465,lightsalmon:16752762,lightseagreen:2142890,lightskyblue:8900346,lightslategray:7833753,lightslategrey:7833753,lightsteelblue:11584734,lightyellow:16777184,lime:65280,limegreen:3329330,linen:16445670,magenta:16711935,maroon:8388608,mediumaquamarine:6737322,mediumblue:205,mediumorchid:12211667,mediumpurple:9662683,mediumseagreen:3978097,mediumslateblue:8087790,mediumspringgreen:64154,mediumturquoise:4772300,mediumvioletred:13047173,midnightblue:1644912,mintcream:16121850,mistyrose:16770273,moccasin:16770229,navajowhite:16768685,navy:128,oldlace:16643558,olive:8421376,olivedrab:7048739,orange:16753920,orangered:16729344,orchid:14315734,palegoldenrod:15657130,palegreen:10025880,paleturquoise:11529966,palevioletred:14381203,papayawhip:16773077,peachpuff:16767673,peru:13468991,pink:16761035,plum:14524637,powderblue:11591910,purple:8388736,rebeccapurple:6697881,red:16711680,rosybrown:12357519,royalblue:4286945,saddlebrown:9127187,salmon:16416882,sandybrown:16032864,seagreen:3050327,seashell:16774638,sienna:10506797,silver:12632256,skyblue:8900331,slateblue:6970061,slategray:7372944,slategrey:7372944,snow:16775930,springgreen:65407,steelblue:4620980,tan:13808780,teal:32896,thistle:14204888,tomato:16737095,turquoise:4251856,violet:15631086,wheat:16113331,white:16777215,whitesmoke:16119285,yellow:16776960,yellowgreen:10145074},Xi={h:0,s:0,l:0},No={h:0,s:0,l:0};function Cl(t,e,n){return n<0&&(n+=1),n>1&&(n-=1),n<1/6?t+(e-t)*6*n:n<1/2?e:n<2/3?t+(e-t)*6*(2/3-n):t}class _t{constructor(e,n,i){return this.isColor=!0,this.r=1,this.g=1,this.b=1,this.set(e,n,i)}set(e,n,i){if(n===void 0&&i===void 0){const s=e;s&&s.isColor?this.copy(s):typeof s=="number"?this.setHex(s):typeof s=="string"&&this.setStyle(s)}else this.setRGB(e,n,i);return this}setScalar(e){return this.r=e,this.g=e,this.b=e,this}setHex(e,n=Ln){return e=Math.floor(e),this.r=(e>>16&255)/255,this.g=(e>>8&255)/255,this.b=(e&255)/255,ht.colorSpaceToWorking(this,n),this}setRGB(e,n,i,s=ht.workingColorSpace){return this.r=e,this.g=n,this.b=i,ht.colorSpaceToWorking(this,s),this}setHSL(e,n,i,s=ht.workingColorSpace){if(e=Hu(e,1),n=ft(n,0,1),i=ft(i,0,1),n===0)this.r=this.g=this.b=i;else{const r=i<=.5?i*(1+n):i+n-i*n,o=2*i-r;this.r=Cl(o,r,e+1/3),this.g=Cl(o,r,e),this.b=Cl(o,r,e-1/3)}return ht.colorSpaceToWorking(this,s),this}setStyle(e,n=Ln){function i(r){r!==void 0&&parseFloat(r)<1&&tt("Color: Alpha component of "+e+" will be ignored.")}let s;if(s=/^(\w+)\(([^\)]*)\)/.exec(e)){let r;const o=s[1],a=s[2];switch(o){case"rgb":case"rgba":if(r=/^\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return i(r[4]),this.setRGB(Math.min(255,parseInt(r[1],10))/255,Math.min(255,parseInt(r[2],10))/255,Math.min(255,parseInt(r[3],10))/255,n);if(r=/^\s*(\d+)\%\s*,\s*(\d+)\%\s*,\s*(\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return i(r[4]),this.setRGB(Math.min(100,parseInt(r[1],10))/100,Math.min(100,parseInt(r[2],10))/100,Math.min(100,parseInt(r[3],10))/100,n);break;case"hsl":case"hsla":if(r=/^\s*(\d*\.?\d+)\s*,\s*(\d*\.?\d+)\%\s*,\s*(\d*\.?\d+)\%\s*(?:,\s*(\d*\.?\d+)\s*)?$/.exec(a))return i(r[4]),this.setHSL(parseFloat(r[1])/360,parseFloat(r[2])/100,parseFloat(r[3])/100,n);break;default:tt("Color: Unknown color model "+e)}}else if(s=/^\#([A-Fa-f\d]+)$/.exec(e)){const r=s[1],o=r.length;if(o===3)return this.setRGB(parseInt(r.charAt(0),16)/15,parseInt(r.charAt(1),16)/15,parseInt(r.charAt(2),16)/15,n);if(o===6)return this.setHex(parseInt(r,16),n);tt("Color: Invalid hex color "+e)}else if(e&&e.length>0)return this.setColorName(e,n);return this}setColorName(e,n=Ln){const i=Dm[e.toLowerCase()];return i!==void 0?this.setHex(i,n):tt("Color: Unknown color "+e),this}clone(){return new this.constructor(this.r,this.g,this.b)}copy(e){return this.r=e.r,this.g=e.g,this.b=e.b,this}copySRGBToLinear(e){return this.r=Li(e.r),this.g=Li(e.g),this.b=Li(e.b),this}copyLinearToSRGB(e){return this.r=dr(e.r),this.g=dr(e.g),this.b=dr(e.b),this}convertSRGBToLinear(){return this.copySRGBToLinear(this),this}convertLinearToSRGB(){return this.copyLinearToSRGB(this),this}getHex(e=Ln){return ht.workingToColorSpace(sn.copy(this),e),Math.round(ft(sn.r*255,0,255))*65536+Math.round(ft(sn.g*255,0,255))*256+Math.round(ft(sn.b*255,0,255))}getHexString(e=Ln){return("000000"+this.getHex(e).toString(16)).slice(-6)}getHSL(e,n=ht.workingColorSpace){ht.workingToColorSpace(sn.copy(this),n);const i=sn.r,s=sn.g,r=sn.b,o=Math.max(i,s,r),a=Math.min(i,s,r);let l,c;const u=(a+o)/2;if(a===o)l=0,c=0;else{const f=o-a;switch(c=u<=.5?f/(o+a):f/(2-o-a),o){case i:l=(s-r)/f+(s<r?6:0);break;case s:l=(r-i)/f+2;break;case r:l=(i-s)/f+4;break}l/=6}return e.h=l,e.s=c,e.l=u,e}getRGB(e,n=ht.workingColorSpace){return ht.workingToColorSpace(sn.copy(this),n),e.r=sn.r,e.g=sn.g,e.b=sn.b,e}getStyle(e=Ln){ht.workingToColorSpace(sn.copy(this),e);const n=sn.r,i=sn.g,s=sn.b;return e!==Ln?`color(${e} ${n.toFixed(3)} ${i.toFixed(3)} ${s.toFixed(3)})`:`rgb(${Math.round(n*255)},${Math.round(i*255)},${Math.round(s*255)})`}offsetHSL(e,n,i){return this.getHSL(Xi),this.setHSL(Xi.h+e,Xi.s+n,Xi.l+i)}add(e){return this.r+=e.r,this.g+=e.g,this.b+=e.b,this}addColors(e,n){return this.r=e.r+n.r,this.g=e.g+n.g,this.b=e.b+n.b,this}addScalar(e){return this.r+=e,this.g+=e,this.b+=e,this}sub(e){return this.r=Math.max(0,this.r-e.r),this.g=Math.max(0,this.g-e.g),this.b=Math.max(0,this.b-e.b),this}multiply(e){return this.r*=e.r,this.g*=e.g,this.b*=e.b,this}multiplyScalar(e){return this.r*=e,this.g*=e,this.b*=e,this}lerp(e,n){return this.r+=(e.r-this.r)*n,this.g+=(e.g-this.g)*n,this.b+=(e.b-this.b)*n,this}lerpColors(e,n,i){return this.r=e.r+(n.r-e.r)*i,this.g=e.g+(n.g-e.g)*i,this.b=e.b+(n.b-e.b)*i,this}lerpHSL(e,n){this.getHSL(Xi),e.getHSL(No);const i=to(Xi.h,No.h,n),s=to(Xi.s,No.s,n),r=to(Xi.l,No.l,n);return this.setHSL(i,s,r),this}setFromVector3(e){return this.r=e.x,this.g=e.y,this.b=e.z,this}applyMatrix3(e){const n=this.r,i=this.g,s=this.b,r=e.elements;return this.r=r[0]*n+r[3]*i+r[6]*s,this.g=r[1]*n+r[4]*i+r[7]*s,this.b=r[2]*n+r[5]*i+r[8]*s,this}equals(e){return e.r===this.r&&e.g===this.g&&e.b===this.b}fromArray(e,n=0){return this.r=e[n],this.g=e[n+1],this.b=e[n+2],this}toArray(e=[],n=0){return e[n]=this.r,e[n+1]=this.g,e[n+2]=this.b,e}fromBufferAttribute(e,n){return this.r=e.getX(n),this.g=e.getY(n),this.b=e.getZ(n),this}toJSON(){return this.getHex()}*[Symbol.iterator](){yield this.r,yield this.g,yield this.b}}const sn=new _t;_t.NAMES=Dm;class DM extends cn{constructor(){super(),this.isScene=!0,this.type="Scene",this.background=null,this.environment=null,this.fog=null,this.backgroundBlurriness=0,this.backgroundIntensity=1,this.backgroundRotation=new ls,this.environmentIntensity=1,this.environmentRotation=new ls,this.overrideMaterial=null,typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}copy(e,n){return super.copy(e,n),e.background!==null&&(this.background=e.background.clone()),e.environment!==null&&(this.environment=e.environment.clone()),e.fog!==null&&(this.fog=e.fog.clone()),this.backgroundBlurriness=e.backgroundBlurriness,this.backgroundIntensity=e.backgroundIntensity,this.backgroundRotation.copy(e.backgroundRotation),this.environmentIntensity=e.environmentIntensity,this.environmentRotation.copy(e.environmentRotation),e.overrideMaterial!==null&&(this.overrideMaterial=e.overrideMaterial.clone()),this.matrixAutoUpdate=e.matrixAutoUpdate,this}toJSON(e){const n=super.toJSON(e);return this.fog!==null&&(n.object.fog=this.fog.toJSON()),this.backgroundBlurriness>0&&(n.object.backgroundBlurriness=this.backgroundBlurriness),this.backgroundIntensity!==1&&(n.object.backgroundIntensity=this.backgroundIntensity),n.object.backgroundRotation=this.backgroundRotation.toArray(),this.environmentIntensity!==1&&(n.object.environmentIntensity=this.environmentIntensity),n.object.environmentRotation=this.environmentRotation.toArray(),n}}const Un=new te,_i=new te,Rl=new te,vi=new te,$s=new te,Xs=new te,Vf=new te,Pl=new te,Il=new te,Ll=new te,Dl=new Bt,Nl=new Bt,Ul=new Bt;class On{constructor(e=new te,n=new te,i=new te){this.a=e,this.b=n,this.c=i}static getNormal(e,n,i,s){s.subVectors(i,n),Un.subVectors(e,n),s.cross(Un);const r=s.lengthSq();return r>0?s.multiplyScalar(1/Math.sqrt(r)):s.set(0,0,0)}static getBarycoord(e,n,i,s,r){Un.subVectors(s,n),_i.subVectors(i,n),Rl.subVectors(e,n);const o=Un.dot(Un),a=Un.dot(_i),l=Un.dot(Rl),c=_i.dot(_i),u=_i.dot(Rl),f=o*c-a*a;if(f===0)return r.set(0,0,0),null;const d=1/f,p=(c*l-a*u)*d,g=(o*u-a*l)*d;return r.set(1-p-g,g,p)}static containsPoint(e,n,i,s){return this.getBarycoord(e,n,i,s,vi)===null?!1:vi.x>=0&&vi.y>=0&&vi.x+vi.y<=1}static getInterpolation(e,n,i,s,r,o,a,l){return this.getBarycoord(e,n,i,s,vi)===null?(l.x=0,l.y=0,"z"in l&&(l.z=0),"w"in l&&(l.w=0),null):(l.setScalar(0),l.addScaledVector(r,vi.x),l.addScaledVector(o,vi.y),l.addScaledVector(a,vi.z),l)}static getInterpolatedAttribute(e,n,i,s,r,o){return Dl.setScalar(0),Nl.setScalar(0),Ul.setScalar(0),Dl.fromBufferAttribute(e,n),Nl.fromBufferAttribute(e,i),Ul.fromBufferAttribute(e,s),o.setScalar(0),o.addScaledVector(Dl,r.x),o.addScaledVector(Nl,r.y),o.addScaledVector(Ul,r.z),o}static isFrontFacing(e,n,i,s){return Un.subVectors(i,n),_i.subVectors(e,n),Un.cross(_i).dot(s)<0}set(e,n,i){return this.a.copy(e),this.b.copy(n),this.c.copy(i),this}setFromPointsAndIndices(e,n,i,s){return this.a.copy(e[n]),this.b.copy(e[i]),this.c.copy(e[s]),this}setFromAttributeAndIndices(e,n,i,s){return this.a.fromBufferAttribute(e,n),this.b.fromBufferAttribute(e,i),this.c.fromBufferAttribute(e,s),this}clone(){return new this.constructor().copy(this)}copy(e){return this.a.copy(e.a),this.b.copy(e.b),this.c.copy(e.c),this}getArea(){return Un.subVectors(this.c,this.b),_i.subVectors(this.a,this.b),Un.cross(_i).length()*.5}getMidpoint(e){return e.addVectors(this.a,this.b).add(this.c).multiplyScalar(1/3)}getNormal(e){return On.getNormal(this.a,this.b,this.c,e)}getPlane(e){return e.setFromCoplanarPoints(this.a,this.b,this.c)}getBarycoord(e,n){return On.getBarycoord(e,this.a,this.b,this.c,n)}getInterpolation(e,n,i,s,r){return On.getInterpolation(e,this.a,this.b,this.c,n,i,s,r)}containsPoint(e){return On.containsPoint(e,this.a,this.b,this.c)}isFrontFacing(e){return On.isFrontFacing(this.a,this.b,this.c,e)}intersectsBox(e){return e.intersectsTriangle(this)}closestPointToPoint(e,n){const i=this.a,s=this.b,r=this.c;let o,a;$s.subVectors(s,i),Xs.subVectors(r,i),Pl.subVectors(e,i);const l=$s.dot(Pl),c=Xs.dot(Pl);if(l<=0&&c<=0)return n.copy(i);Il.subVectors(e,s);const u=$s.dot(Il),f=Xs.dot(Il);if(u>=0&&f<=u)return n.copy(s);const d=l*f-u*c;if(d<=0&&l>=0&&u<=0)return o=l/(l-u),n.copy(i).addScaledVector($s,o);Ll.subVectors(e,r);const p=$s.dot(Ll),g=Xs.dot(Ll);if(g>=0&&p<=g)return n.copy(r);const M=p*c-l*g;if(M<=0&&c>=0&&g<=0)return a=c/(c-g),n.copy(i).addScaledVector(Xs,a);const _=u*g-p*f;if(_<=0&&f-u>=0&&p-g>=0)return Vf.subVectors(r,s),a=(f-u)/(f-u+(p-g)),n.copy(s).addScaledVector(Vf,a);const m=1/(_+M+d);return o=M*m,a=d*m,n.copy(i).addScaledVector($s,o).addScaledVector(Xs,a)}equals(e){return e.a.equals(this.a)&&e.b.equals(this.b)&&e.c.equals(this.c)}}class yo{constructor(e=new te(1/0,1/0,1/0),n=new te(-1/0,-1/0,-1/0)){this.isBox3=!0,this.min=e,this.max=n}set(e,n){return this.min.copy(e),this.max.copy(n),this}setFromArray(e){this.makeEmpty();for(let n=0,i=e.length;n<i;n+=3)this.expandByPoint(Fn.fromArray(e,n));return this}setFromBufferAttribute(e){this.makeEmpty();for(let n=0,i=e.count;n<i;n++)this.expandByPoint(Fn.fromBufferAttribute(e,n));return this}setFromPoints(e){this.makeEmpty();for(let n=0,i=e.length;n<i;n++)this.expandByPoint(e[n]);return this}setFromCenterAndSize(e,n){const i=Fn.copy(n).multiplyScalar(.5);return this.min.copy(e).sub(i),this.max.copy(e).add(i),this}setFromObject(e,n=!1){return this.makeEmpty(),this.expandByObject(e,n)}clone(){return new this.constructor().copy(this)}copy(e){return this.min.copy(e.min),this.max.copy(e.max),this}makeEmpty(){return this.min.x=this.min.y=this.min.z=1/0,this.max.x=this.max.y=this.max.z=-1/0,this}isEmpty(){return this.max.x<this.min.x||this.max.y<this.min.y||this.max.z<this.min.z}getCenter(e){return this.isEmpty()?e.set(0,0,0):e.addVectors(this.min,this.max).multiplyScalar(.5)}getSize(e){return this.isEmpty()?e.set(0,0,0):e.subVectors(this.max,this.min)}expandByPoint(e){return this.min.min(e),this.max.max(e),this}expandByVector(e){return this.min.sub(e),this.max.add(e),this}expandByScalar(e){return this.min.addScalar(-e),this.max.addScalar(e),this}expandByObject(e,n=!1){e.updateWorldMatrix(!1,!1);const i=e.geometry;if(i!==void 0){const r=i.getAttribute("position");if(n===!0&&r!==void 0&&e.isInstancedMesh!==!0)for(let o=0,a=r.count;o<a;o++)e.isMesh===!0?e.getVertexPosition(o,Fn):Fn.fromBufferAttribute(r,o),Fn.applyMatrix4(e.matrixWorld),this.expandByPoint(Fn);else e.boundingBox!==void 0?(e.boundingBox===null&&e.computeBoundingBox(),Uo.copy(e.boundingBox)):(i.boundingBox===null&&i.computeBoundingBox(),Uo.copy(i.boundingBox)),Uo.applyMatrix4(e.matrixWorld),this.union(Uo)}const s=e.children;for(let r=0,o=s.length;r<o;r++)this.expandByObject(s[r],n);return this}containsPoint(e){return e.x>=this.min.x&&e.x<=this.max.x&&e.y>=this.min.y&&e.y<=this.max.y&&e.z>=this.min.z&&e.z<=this.max.z}containsBox(e){return this.min.x<=e.min.x&&e.max.x<=this.max.x&&this.min.y<=e.min.y&&e.max.y<=this.max.y&&this.min.z<=e.min.z&&e.max.z<=this.max.z}getParameter(e,n){return n.set((e.x-this.min.x)/(this.max.x-this.min.x),(e.y-this.min.y)/(this.max.y-this.min.y),(e.z-this.min.z)/(this.max.z-this.min.z))}intersectsBox(e){return e.max.x>=this.min.x&&e.min.x<=this.max.x&&e.max.y>=this.min.y&&e.min.y<=this.max.y&&e.max.z>=this.min.z&&e.min.z<=this.max.z}intersectsSphere(e){return this.clampPoint(e.center,Fn),Fn.distanceToSquared(e.center)<=e.radius*e.radius}intersectsPlane(e){let n,i;return e.normal.x>0?(n=e.normal.x*this.min.x,i=e.normal.x*this.max.x):(n=e.normal.x*this.max.x,i=e.normal.x*this.min.x),e.normal.y>0?(n+=e.normal.y*this.min.y,i+=e.normal.y*this.max.y):(n+=e.normal.y*this.max.y,i+=e.normal.y*this.min.y),e.normal.z>0?(n+=e.normal.z*this.min.z,i+=e.normal.z*this.max.z):(n+=e.normal.z*this.max.z,i+=e.normal.z*this.min.z),n<=-e.constant&&i>=-e.constant}intersectsTriangle(e){if(this.isEmpty())return!1;this.getCenter(Nr),Fo.subVectors(this.max,Nr),qs.subVectors(e.a,Nr),Ys.subVectors(e.b,Nr),js.subVectors(e.c,Nr),qi.subVectors(Ys,qs),Yi.subVectors(js,Ys),ms.subVectors(qs,js);let n=[0,-qi.z,qi.y,0,-Yi.z,Yi.y,0,-ms.z,ms.y,qi.z,0,-qi.x,Yi.z,0,-Yi.x,ms.z,0,-ms.x,-qi.y,qi.x,0,-Yi.y,Yi.x,0,-ms.y,ms.x,0];return!Fl(n,qs,Ys,js,Fo)||(n=[1,0,0,0,1,0,0,0,1],!Fl(n,qs,Ys,js,Fo))?!1:(Oo.crossVectors(qi,Yi),n=[Oo.x,Oo.y,Oo.z],Fl(n,qs,Ys,js,Fo))}clampPoint(e,n){return n.copy(e).clamp(this.min,this.max)}distanceToPoint(e){return this.clampPoint(e,Fn).distanceTo(e)}getBoundingSphere(e){return this.isEmpty()?e.makeEmpty():(this.getCenter(e.center),e.radius=this.getSize(Fn).length()*.5),e}intersect(e){return this.min.max(e.min),this.max.min(e.max),this.isEmpty()&&this.makeEmpty(),this}union(e){return this.min.min(e.min),this.max.max(e.max),this}applyMatrix4(e){return this.isEmpty()?this:(xi[0].set(this.min.x,this.min.y,this.min.z).applyMatrix4(e),xi[1].set(this.min.x,this.min.y,this.max.z).applyMatrix4(e),xi[2].set(this.min.x,this.max.y,this.min.z).applyMatrix4(e),xi[3].set(this.min.x,this.max.y,this.max.z).applyMatrix4(e),xi[4].set(this.max.x,this.min.y,this.min.z).applyMatrix4(e),xi[5].set(this.max.x,this.min.y,this.max.z).applyMatrix4(e),xi[6].set(this.max.x,this.max.y,this.min.z).applyMatrix4(e),xi[7].set(this.max.x,this.max.y,this.max.z).applyMatrix4(e),this.setFromPoints(xi),this)}translate(e){return this.min.add(e),this.max.add(e),this}equals(e){return e.min.equals(this.min)&&e.max.equals(this.max)}toJSON(){return{min:this.min.toArray(),max:this.max.toArray()}}fromJSON(e){return this.min.fromArray(e.min),this.max.fromArray(e.max),this}}const xi=[new te,new te,new te,new te,new te,new te,new te,new te],Fn=new te,Uo=new yo,qs=new te,Ys=new te,js=new te,qi=new te,Yi=new te,ms=new te,Nr=new te,Fo=new te,Oo=new te,gs=new te;function Fl(t,e,n,i,s){for(let r=0,o=t.length-3;r<=o;r+=3){gs.fromArray(t,r);const a=s.x*Math.abs(gs.x)+s.y*Math.abs(gs.y)+s.z*Math.abs(gs.z),l=e.dot(gs),c=n.dot(gs),u=i.dot(gs);if(Math.max(-Math.max(l,c,u),Math.min(l,c,u))>a)return!1}return!0}const Xt=new te,Bo=new xt;let NM=0;class ui extends Us{constructor(e,n,i=!1){if(super(),Array.isArray(e))throw new TypeError("THREE.BufferAttribute: array should be a Typed Array.");this.isBufferAttribute=!0,Object.defineProperty(this,"id",{value:NM++}),this.name="",this.array=e,this.itemSize=n,this.count=e!==void 0?e.length/n:0,this.normalized=i,this.usage=Tf,this.updateRanges=[],this.gpuType=ri,this.version=0}onUploadCallback(){}set needsUpdate(e){e===!0&&this.version++}setUsage(e){return this.usage=e,this}addUpdateRange(e,n){this.updateRanges.push({start:e,count:n})}clearUpdateRanges(){this.updateRanges.length=0}copy(e){return this.name=e.name,this.array=new e.array.constructor(e.array),this.itemSize=e.itemSize,this.count=e.count,this.normalized=e.normalized,this.usage=e.usage,this.gpuType=e.gpuType,this}copyAt(e,n,i){e*=this.itemSize,i*=n.itemSize;for(let s=0,r=this.itemSize;s<r;s++)this.array[e+s]=n.array[i+s];return this}copyArray(e){return this.array.set(e),this}applyMatrix3(e){if(this.itemSize===2)for(let n=0,i=this.count;n<i;n++)Bo.fromBufferAttribute(this,n),Bo.applyMatrix3(e),this.setXY(n,Bo.x,Bo.y);else if(this.itemSize===3)for(let n=0,i=this.count;n<i;n++)Xt.fromBufferAttribute(this,n),Xt.applyMatrix3(e),this.setXYZ(n,Xt.x,Xt.y,Xt.z);return this}applyMatrix4(e){for(let n=0,i=this.count;n<i;n++)Xt.fromBufferAttribute(this,n),Xt.applyMatrix4(e),this.setXYZ(n,Xt.x,Xt.y,Xt.z);return this}applyNormalMatrix(e){for(let n=0,i=this.count;n<i;n++)Xt.fromBufferAttribute(this,n),Xt.applyNormalMatrix(e),this.setXYZ(n,Xt.x,Xt.y,Xt.z);return this}transformDirection(e){for(let n=0,i=this.count;n<i;n++)Xt.fromBufferAttribute(this,n),Xt.transformDirection(e),this.setXYZ(n,Xt.x,Xt.y,Xt.z);return this}set(e,n=0){return this.array.set(e,n),this}getComponent(e,n){let i=this.array[e*this.itemSize+n];return this.normalized&&(i=nr(i,this.array)),i}setComponent(e,n,i){return this.normalized&&(i=dn(i,this.array)),this.array[e*this.itemSize+n]=i,this}getX(e){let n=this.array[e*this.itemSize];return this.normalized&&(n=nr(n,this.array)),n}setX(e,n){return this.normalized&&(n=dn(n,this.array)),this.array[e*this.itemSize]=n,this}getY(e){let n=this.array[e*this.itemSize+1];return this.normalized&&(n=nr(n,this.array)),n}setY(e,n){return this.normalized&&(n=dn(n,this.array)),this.array[e*this.itemSize+1]=n,this}getZ(e){let n=this.array[e*this.itemSize+2];return this.normalized&&(n=nr(n,this.array)),n}setZ(e,n){return this.normalized&&(n=dn(n,this.array)),this.array[e*this.itemSize+2]=n,this}getW(e){let n=this.array[e*this.itemSize+3];return this.normalized&&(n=nr(n,this.array)),n}setW(e,n){return this.normalized&&(n=dn(n,this.array)),this.array[e*this.itemSize+3]=n,this}setXY(e,n,i){return e*=this.itemSize,this.normalized&&(n=dn(n,this.array),i=dn(i,this.array)),this.array[e+0]=n,this.array[e+1]=i,this}setXYZ(e,n,i,s){return e*=this.itemSize,this.normalized&&(n=dn(n,this.array),i=dn(i,this.array),s=dn(s,this.array)),this.array[e+0]=n,this.array[e+1]=i,this.array[e+2]=s,this}setXYZW(e,n,i,s,r){return e*=this.itemSize,this.normalized&&(n=dn(n,this.array),i=dn(i,this.array),s=dn(s,this.array),r=dn(r,this.array)),this.array[e+0]=n,this.array[e+1]=i,this.array[e+2]=s,this.array[e+3]=r,this}onUpload(e){return this.onUploadCallback=e,this}clone(){return new this.constructor(this.array,this.itemSize).copy(this)}toJSON(){const e={itemSize:this.itemSize,type:this.array.constructor.name,array:Array.from(this.array),normalized:this.normalized};return this.name!==""&&(e.name=this.name),this.usage!==Tf&&(e.usage=this.usage),e}dispose(){this.dispatchEvent({type:"dispose"})}}class Nm extends ui{constructor(e,n,i){super(new Uint16Array(e),n,i)}}class Um extends ui{constructor(e,n,i){super(new Uint32Array(e),n,i)}}class vn extends ui{constructor(e,n,i){super(new Float32Array(e),n,i)}}const UM=new yo,Ur=new te,Ol=new te;class $u{constructor(e=new te,n=-1){this.isSphere=!0,this.center=e,this.radius=n}set(e,n){return this.center.copy(e),this.radius=n,this}setFromPoints(e,n){const i=this.center;n!==void 0?i.copy(n):UM.setFromPoints(e).getCenter(i);let s=0;for(let r=0,o=e.length;r<o;r++)s=Math.max(s,i.distanceToSquared(e[r]));return this.radius=Math.sqrt(s),this}copy(e){return this.center.copy(e.center),this.radius=e.radius,this}isEmpty(){return this.radius<0}makeEmpty(){return this.center.set(0,0,0),this.radius=-1,this}containsPoint(e){return e.distanceToSquared(this.center)<=this.radius*this.radius}distanceToPoint(e){return e.distanceTo(this.center)-this.radius}intersectsSphere(e){const n=this.radius+e.radius;return e.center.distanceToSquared(this.center)<=n*n}intersectsBox(e){return e.intersectsSphere(this)}intersectsPlane(e){return Math.abs(e.distanceToPoint(this.center))<=this.radius}clampPoint(e,n){const i=this.center.distanceToSquared(e);return n.copy(e),i>this.radius*this.radius&&(n.sub(this.center).normalize(),n.multiplyScalar(this.radius).add(this.center)),n}getBoundingBox(e){return this.isEmpty()?(e.makeEmpty(),e):(e.set(this.center,this.center),e.expandByScalar(this.radius),e)}applyMatrix4(e){return this.center.applyMatrix4(e),this.radius=this.radius*e.getMaxScaleOnAxis(),this}translate(e){return this.center.add(e),this}expandByPoint(e){if(this.isEmpty())return this.center.copy(e),this.radius=0,this;Ur.subVectors(e,this.center);const n=Ur.lengthSq();if(n>this.radius*this.radius){const i=Math.sqrt(n),s=(i-this.radius)*.5;this.center.addScaledVector(Ur,s/i),this.radius+=s}return this}union(e){return e.isEmpty()?this:this.isEmpty()?(this.copy(e),this):(this.center.equals(e.center)===!0?this.radius=Math.max(this.radius,e.radius):(Ol.subVectors(e.center,this.center).setLength(e.radius),this.expandByPoint(Ur.copy(e.center).add(Ol)),this.expandByPoint(Ur.copy(e.center).sub(Ol))),this)}equals(e){return e.center.equals(this.center)&&e.radius===this.radius}clone(){return new this.constructor().copy(this)}toJSON(){return{radius:this.radius,center:this.center.toArray()}}fromJSON(e){return this.radius=e.radius,this.center.fromArray(e.center),this}}let FM=0;const In=new $t,Bl=new cn,Ks=new te,En=new yo,Fr=new yo,Kt=new te;class $n extends Us{constructor(){super(),this.isBufferGeometry=!0,Object.defineProperty(this,"id",{value:FM++}),this.uuid=Tr(),this.name="",this.type="BufferGeometry",this.index=null,this.indirect=null,this.indirectOffset=0,this.attributes={},this.morphAttributes={},this.morphTargetsRelative=!1,this.groups=[],this.boundingBox=null,this.boundingSphere=null,this.drawRange={start:0,count:1/0},this.userData={}}getIndex(){return this.index}setIndex(e){return Array.isArray(e)?this.index=new(eM(e)?Um:Nm)(e,1):this.index=e,this}setIndirect(e,n=0){return this.indirect=e,this.indirectOffset=n,this}getIndirect(){return this.indirect}getAttribute(e){return this.attributes[e]}setAttribute(e,n){return this.attributes[e]=n,this}deleteAttribute(e){return delete this.attributes[e],this}hasAttribute(e){return this.attributes[e]!==void 0}addGroup(e,n,i=0){this.groups.push({start:e,count:n,materialIndex:i})}clearGroups(){this.groups=[]}setDrawRange(e,n){this.drawRange.start=e,this.drawRange.count=n}applyMatrix4(e){const n=this.attributes.position;n!==void 0&&(n.applyMatrix4(e),n.needsUpdate=!0);const i=this.attributes.normal;if(i!==void 0){const r=new ot().getNormalMatrix(e);i.applyNormalMatrix(r),i.needsUpdate=!0}const s=this.attributes.tangent;return s!==void 0&&(s.transformDirection(e),s.needsUpdate=!0),this.boundingBox!==null&&this.computeBoundingBox(),this.boundingSphere!==null&&this.computeBoundingSphere(),this}applyQuaternion(e){return In.makeRotationFromQuaternion(e),this.applyMatrix4(In),this}rotateX(e){return In.makeRotationX(e),this.applyMatrix4(In),this}rotateY(e){return In.makeRotationY(e),this.applyMatrix4(In),this}rotateZ(e){return In.makeRotationZ(e),this.applyMatrix4(In),this}translate(e,n,i){return In.makeTranslation(e,n,i),this.applyMatrix4(In),this}scale(e,n,i){return In.makeScale(e,n,i),this.applyMatrix4(In),this}lookAt(e){return Bl.lookAt(e),Bl.updateMatrix(),this.applyMatrix4(Bl.matrix),this}center(){return this.computeBoundingBox(),this.boundingBox.getCenter(Ks).negate(),this.translate(Ks.x,Ks.y,Ks.z),this}setFromPoints(e){const n=this.getAttribute("position");if(n===void 0){const i=[];for(let s=0,r=e.length;s<r;s++){const o=e[s];i.push(o.x,o.y,o.z||0)}this.setAttribute("position",new vn(i,3))}else{const i=Math.min(e.length,n.count);for(let s=0;s<i;s++){const r=e[s];n.setXYZ(s,r.x,r.y,r.z||0)}e.length>n.count&&tt("BufferGeometry: Buffer size too small for points data. Use .dispose() and create a new geometry."),n.needsUpdate=!0}return this}computeBoundingBox(){this.boundingBox===null&&(this.boundingBox=new yo);const e=this.attributes.position,n=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){gt("BufferGeometry.computeBoundingBox(): GLBufferAttribute requires a manual bounding box.",this),this.boundingBox.set(new te(-1/0,-1/0,-1/0),new te(1/0,1/0,1/0));return}if(e!==void 0){if(this.boundingBox.setFromBufferAttribute(e),n)for(let i=0,s=n.length;i<s;i++){const r=n[i];En.setFromBufferAttribute(r),this.morphTargetsRelative?(Kt.addVectors(this.boundingBox.min,En.min),this.boundingBox.expandByPoint(Kt),Kt.addVectors(this.boundingBox.max,En.max),this.boundingBox.expandByPoint(Kt)):(this.boundingBox.expandByPoint(En.min),this.boundingBox.expandByPoint(En.max))}}else this.boundingBox.makeEmpty();(isNaN(this.boundingBox.min.x)||isNaN(this.boundingBox.min.y)||isNaN(this.boundingBox.min.z))&&gt('BufferGeometry.computeBoundingBox(): Computed min/max have NaN values. The "position" attribute is likely to have NaN values.',this)}computeBoundingSphere(){this.boundingSphere===null&&(this.boundingSphere=new $u);const e=this.attributes.position,n=this.morphAttributes.position;if(e&&e.isGLBufferAttribute){gt("BufferGeometry.computeBoundingSphere(): GLBufferAttribute requires a manual bounding sphere.",this),this.boundingSphere.set(new te,1/0);return}if(e){const i=this.boundingSphere.center;if(En.setFromBufferAttribute(e),n)for(let r=0,o=n.length;r<o;r++){const a=n[r];Fr.setFromBufferAttribute(a),this.morphTargetsRelative?(Kt.addVectors(En.min,Fr.min),En.expandByPoint(Kt),Kt.addVectors(En.max,Fr.max),En.expandByPoint(Kt)):(En.expandByPoint(Fr.min),En.expandByPoint(Fr.max))}En.getCenter(i);let s=0;for(let r=0,o=e.count;r<o;r++)Kt.fromBufferAttribute(e,r),s=Math.max(s,i.distanceToSquared(Kt));if(n)for(let r=0,o=n.length;r<o;r++){const a=n[r],l=this.morphTargetsRelative;for(let c=0,u=a.count;c<u;c++)Kt.fromBufferAttribute(a,c),l&&(Ks.fromBufferAttribute(e,c),Kt.add(Ks)),s=Math.max(s,i.distanceToSquared(Kt))}this.boundingSphere.radius=Math.sqrt(s),isNaN(this.boundingSphere.radius)&&gt('BufferGeometry.computeBoundingSphere(): Computed radius is NaN. The "position" attribute is likely to have NaN values.',this)}}computeTangents(){const e=this.index,n=this.attributes;if(e===null||n.position===void 0||n.normal===void 0||n.uv===void 0){gt("BufferGeometry: .computeTangents() failed. Missing required attributes (index, position, normal or uv)");return}const i=n.position,s=n.normal,r=n.uv;this.hasAttribute("tangent")===!1&&this.setAttribute("tangent",new ui(new Float32Array(4*i.count),4));const o=this.getAttribute("tangent"),a=[],l=[];for(let x=0;x<i.count;x++)a[x]=new te,l[x]=new te;const c=new te,u=new te,f=new te,d=new xt,p=new xt,g=new xt,M=new te,_=new te;function m(x,E,V){c.fromBufferAttribute(i,x),u.fromBufferAttribute(i,E),f.fromBufferAttribute(i,V),d.fromBufferAttribute(r,x),p.fromBufferAttribute(r,E),g.fromBufferAttribute(r,V),u.sub(c),f.sub(c),p.sub(d),g.sub(d);const D=1/(p.x*g.y-g.x*p.y);isFinite(D)&&(M.copy(u).multiplyScalar(g.y).addScaledVector(f,-p.y).multiplyScalar(D),_.copy(f).multiplyScalar(p.x).addScaledVector(u,-g.x).multiplyScalar(D),a[x].add(M),a[E].add(M),a[V].add(M),l[x].add(_),l[E].add(_),l[V].add(_))}let v=this.groups;v.length===0&&(v=[{start:0,count:e.count}]);for(let x=0,E=v.length;x<E;++x){const V=v[x],D=V.start,F=V.count;for(let Z=D,ee=D+F;Z<ee;Z+=3)m(e.getX(Z+0),e.getX(Z+1),e.getX(Z+2))}const w=new te,b=new te,L=new te,C=new te;function T(x){L.fromBufferAttribute(s,x),C.copy(L);const E=a[x];w.copy(E),w.sub(L.multiplyScalar(L.dot(E))).normalize(),b.crossVectors(C,E);const D=b.dot(l[x])<0?-1:1;o.setXYZW(x,w.x,w.y,w.z,D)}for(let x=0,E=v.length;x<E;++x){const V=v[x],D=V.start,F=V.count;for(let Z=D,ee=D+F;Z<ee;Z+=3)T(e.getX(Z+0)),T(e.getX(Z+1)),T(e.getX(Z+2))}}computeVertexNormals(){const e=this.index,n=this.getAttribute("position");if(n!==void 0){let i=this.getAttribute("normal");if(i===void 0)i=new ui(new Float32Array(n.count*3),3),this.setAttribute("normal",i);else for(let d=0,p=i.count;d<p;d++)i.setXYZ(d,0,0,0);const s=new te,r=new te,o=new te,a=new te,l=new te,c=new te,u=new te,f=new te;if(e)for(let d=0,p=e.count;d<p;d+=3){const g=e.getX(d+0),M=e.getX(d+1),_=e.getX(d+2);s.fromBufferAttribute(n,g),r.fromBufferAttribute(n,M),o.fromBufferAttribute(n,_),u.subVectors(o,r),f.subVectors(s,r),u.cross(f),a.fromBufferAttribute(i,g),l.fromBufferAttribute(i,M),c.fromBufferAttribute(i,_),a.add(u),l.add(u),c.add(u),i.setXYZ(g,a.x,a.y,a.z),i.setXYZ(M,l.x,l.y,l.z),i.setXYZ(_,c.x,c.y,c.z)}else for(let d=0,p=n.count;d<p;d+=3)s.fromBufferAttribute(n,d+0),r.fromBufferAttribute(n,d+1),o.fromBufferAttribute(n,d+2),u.subVectors(o,r),f.subVectors(s,r),u.cross(f),i.setXYZ(d+0,u.x,u.y,u.z),i.setXYZ(d+1,u.x,u.y,u.z),i.setXYZ(d+2,u.x,u.y,u.z);this.normalizeNormals(),i.needsUpdate=!0}}normalizeNormals(){const e=this.attributes.normal;for(let n=0,i=e.count;n<i;n++)Kt.fromBufferAttribute(e,n),Kt.normalize(),e.setXYZ(n,Kt.x,Kt.y,Kt.z)}toNonIndexed(){function e(a,l){const c=a.array,u=a.itemSize,f=a.normalized,d=new c.constructor(l.length*u);let p=0,g=0;for(let M=0,_=l.length;M<_;M++){a.isInterleavedBufferAttribute?p=l[M]*a.data.stride+a.offset:p=l[M]*u;for(let m=0;m<u;m++)d[g++]=c[p++]}return new ui(d,u,f)}if(this.index===null)return tt("BufferGeometry.toNonIndexed(): BufferGeometry is already non-indexed."),this;const n=new $n,i=this.index.array,s=this.attributes;for(const a in s){const l=s[a],c=e(l,i);n.setAttribute(a,c)}const r=this.morphAttributes;for(const a in r){const l=[],c=r[a];for(let u=0,f=c.length;u<f;u++){const d=c[u],p=e(d,i);l.push(p)}n.morphAttributes[a]=l}n.morphTargetsRelative=this.morphTargetsRelative;const o=this.groups;for(let a=0,l=o.length;a<l;a++){const c=o[a];n.addGroup(c.start,c.count,c.materialIndex)}return n}toJSON(){const e={metadata:{version:4.7,type:"BufferGeometry",generator:"BufferGeometry.toJSON"}};if(e.uuid=this.uuid,e.type=this.type,this.name!==""&&(e.name=this.name),Object.keys(this.userData).length>0&&(e.userData=this.userData),this.parameters!==void 0){const l=this.parameters;for(const c in l)l[c]!==void 0&&(e[c]=l[c]);return e}e.data={attributes:{}};const n=this.index;n!==null&&(e.data.index={type:n.array.constructor.name,array:Array.prototype.slice.call(n.array)});const i=this.attributes;for(const l in i){const c=i[l];e.data.attributes[l]=c.toJSON(e.data)}const s={};let r=!1;for(const l in this.morphAttributes){const c=this.morphAttributes[l],u=[];for(let f=0,d=c.length;f<d;f++){const p=c[f];u.push(p.toJSON(e.data))}u.length>0&&(s[l]=u,r=!0)}r&&(e.data.morphAttributes=s,e.data.morphTargetsRelative=this.morphTargetsRelative);const o=this.groups;o.length>0&&(e.data.groups=JSON.parse(JSON.stringify(o)));const a=this.boundingSphere;return a!==null&&(e.data.boundingSphere=a.toJSON()),e}clone(){return new this.constructor().copy(this)}copy(e){this.index=null,this.attributes={},this.morphAttributes={},this.groups=[],this.boundingBox=null,this.boundingSphere=null;const n={};this.name=e.name;const i=e.index;i!==null&&this.setIndex(i.clone());const s=e.attributes;for(const c in s){const u=s[c];this.setAttribute(c,u.clone(n))}const r=e.morphAttributes;for(const c in r){const u=[],f=r[c];for(let d=0,p=f.length;d<p;d++)u.push(f[d].clone(n));this.morphAttributes[c]=u}this.morphTargetsRelative=e.morphTargetsRelative;const o=e.groups;for(let c=0,u=o.length;c<u;c++){const f=o[c];this.addGroup(f.start,f.count,f.materialIndex)}const a=e.boundingBox;a!==null&&(this.boundingBox=a.clone());const l=e.boundingSphere;return l!==null&&(this.boundingSphere=l.clone()),this.drawRange.start=e.drawRange.start,this.drawRange.count=e.drawRange.count,this.userData=e.userData,this}dispose(){this.dispatchEvent({type:"dispose"})}}let OM=0;class bo extends Us{constructor(){super(),this.isMaterial=!0,Object.defineProperty(this,"id",{value:OM++}),this.uuid=Tr(),this.name="",this.type="Material",this.blending=ur,this.side=as,this.vertexColors=!1,this.opacity=1,this.transparent=!1,this.alphaHash=!1,this.blendSrc=xc,this.blendDst=Sc,this.blendEquation=bs,this.blendSrcAlpha=null,this.blendDstAlpha=null,this.blendEquationAlpha=null,this.blendColor=new _t(0,0,0),this.blendAlpha=0,this.depthFunc=vr,this.depthTest=!0,this.depthWrite=!0,this.stencilWriteMask=255,this.stencilFunc=Ef,this.stencilRef=0,this.stencilFuncMask=255,this.stencilFail=Vs,this.stencilZFail=Vs,this.stencilZPass=Vs,this.stencilWrite=!1,this.clippingPlanes=null,this.clipIntersection=!1,this.clipShadows=!1,this.shadowSide=null,this.colorWrite=!0,this.precision=null,this.polygonOffset=!1,this.polygonOffsetFactor=0,this.polygonOffsetUnits=0,this.dithering=!1,this.alphaToCoverage=!1,this.premultipliedAlpha=!1,this.forceSinglePass=!1,this.allowOverride=!0,this.visible=!0,this.toneMapped=!0,this.userData={},this.version=0,this._alphaTest=0}get alphaTest(){return this._alphaTest}set alphaTest(e){this._alphaTest>0!=e>0&&this.version++,this._alphaTest=e}onBeforeRender(){}onBeforeCompile(){}customProgramCacheKey(){return this.onBeforeCompile.toString()}setValues(e){if(e!==void 0)for(const n in e){const i=e[n];if(i===void 0){tt(`Material: parameter '${n}' has value of undefined.`);continue}const s=this[n];if(s===void 0){tt(`Material: '${n}' is not a property of THREE.${this.type}.`);continue}s&&s.isColor?s.set(i):s&&s.isVector3&&i&&i.isVector3?s.copy(i):this[n]=i}}toJSON(e){const n=e===void 0||typeof e=="string";n&&(e={textures:{},images:{}});const i={metadata:{version:4.7,type:"Material",generator:"Material.toJSON"}};i.uuid=this.uuid,i.type=this.type,this.name!==""&&(i.name=this.name),this.color&&this.color.isColor&&(i.color=this.color.getHex()),this.roughness!==void 0&&(i.roughness=this.roughness),this.metalness!==void 0&&(i.metalness=this.metalness),this.sheen!==void 0&&(i.sheen=this.sheen),this.sheenColor&&this.sheenColor.isColor&&(i.sheenColor=this.sheenColor.getHex()),this.sheenRoughness!==void 0&&(i.sheenRoughness=this.sheenRoughness),this.emissive&&this.emissive.isColor&&(i.emissive=this.emissive.getHex()),this.emissiveIntensity!==void 0&&this.emissiveIntensity!==1&&(i.emissiveIntensity=this.emissiveIntensity),this.specular&&this.specular.isColor&&(i.specular=this.specular.getHex()),this.specularIntensity!==void 0&&(i.specularIntensity=this.specularIntensity),this.specularColor&&this.specularColor.isColor&&(i.specularColor=this.specularColor.getHex()),this.shininess!==void 0&&(i.shininess=this.shininess),this.clearcoat!==void 0&&(i.clearcoat=this.clearcoat),this.clearcoatRoughness!==void 0&&(i.clearcoatRoughness=this.clearcoatRoughness),this.clearcoatMap&&this.clearcoatMap.isTexture&&(i.clearcoatMap=this.clearcoatMap.toJSON(e).uuid),this.clearcoatRoughnessMap&&this.clearcoatRoughnessMap.isTexture&&(i.clearcoatRoughnessMap=this.clearcoatRoughnessMap.toJSON(e).uuid),this.clearcoatNormalMap&&this.clearcoatNormalMap.isTexture&&(i.clearcoatNormalMap=this.clearcoatNormalMap.toJSON(e).uuid,i.clearcoatNormalScale=this.clearcoatNormalScale.toArray()),this.sheenColorMap&&this.sheenColorMap.isTexture&&(i.sheenColorMap=this.sheenColorMap.toJSON(e).uuid),this.sheenRoughnessMap&&this.sheenRoughnessMap.isTexture&&(i.sheenRoughnessMap=this.sheenRoughnessMap.toJSON(e).uuid),this.dispersion!==void 0&&(i.dispersion=this.dispersion),this.iridescence!==void 0&&(i.iridescence=this.iridescence),this.iridescenceIOR!==void 0&&(i.iridescenceIOR=this.iridescenceIOR),this.iridescenceThicknessRange!==void 0&&(i.iridescenceThicknessRange=this.iridescenceThicknessRange),this.iridescenceMap&&this.iridescenceMap.isTexture&&(i.iridescenceMap=this.iridescenceMap.toJSON(e).uuid),this.iridescenceThicknessMap&&this.iridescenceThicknessMap.isTexture&&(i.iridescenceThicknessMap=this.iridescenceThicknessMap.toJSON(e).uuid),this.anisotropy!==void 0&&(i.anisotropy=this.anisotropy),this.anisotropyRotation!==void 0&&(i.anisotropyRotation=this.anisotropyRotation),this.anisotropyMap&&this.anisotropyMap.isTexture&&(i.anisotropyMap=this.anisotropyMap.toJSON(e).uuid),this.map&&this.map.isTexture&&(i.map=this.map.toJSON(e).uuid),this.matcap&&this.matcap.isTexture&&(i.matcap=this.matcap.toJSON(e).uuid),this.alphaMap&&this.alphaMap.isTexture&&(i.alphaMap=this.alphaMap.toJSON(e).uuid),this.lightMap&&this.lightMap.isTexture&&(i.lightMap=this.lightMap.toJSON(e).uuid,i.lightMapIntensity=this.lightMapIntensity),this.aoMap&&this.aoMap.isTexture&&(i.aoMap=this.aoMap.toJSON(e).uuid,i.aoMapIntensity=this.aoMapIntensity),this.bumpMap&&this.bumpMap.isTexture&&(i.bumpMap=this.bumpMap.toJSON(e).uuid,i.bumpScale=this.bumpScale),this.normalMap&&this.normalMap.isTexture&&(i.normalMap=this.normalMap.toJSON(e).uuid,i.normalMapType=this.normalMapType,i.normalScale=this.normalScale.toArray()),this.displacementMap&&this.displacementMap.isTexture&&(i.displacementMap=this.displacementMap.toJSON(e).uuid,i.displacementScale=this.displacementScale,i.displacementBias=this.displacementBias),this.roughnessMap&&this.roughnessMap.isTexture&&(i.roughnessMap=this.roughnessMap.toJSON(e).uuid),this.metalnessMap&&this.metalnessMap.isTexture&&(i.metalnessMap=this.metalnessMap.toJSON(e).uuid),this.emissiveMap&&this.emissiveMap.isTexture&&(i.emissiveMap=this.emissiveMap.toJSON(e).uuid),this.specularMap&&this.specularMap.isTexture&&(i.specularMap=this.specularMap.toJSON(e).uuid),this.specularIntensityMap&&this.specularIntensityMap.isTexture&&(i.specularIntensityMap=this.specularIntensityMap.toJSON(e).uuid),this.specularColorMap&&this.specularColorMap.isTexture&&(i.specularColorMap=this.specularColorMap.toJSON(e).uuid),this.envMap&&this.envMap.isTexture&&(i.envMap=this.envMap.toJSON(e).uuid,this.combine!==void 0&&(i.combine=this.combine)),this.envMapRotation!==void 0&&(i.envMapRotation=this.envMapRotation.toArray()),this.envMapIntensity!==void 0&&(i.envMapIntensity=this.envMapIntensity),this.reflectivity!==void 0&&(i.reflectivity=this.reflectivity),this.refractionRatio!==void 0&&(i.refractionRatio=this.refractionRatio),this.gradientMap&&this.gradientMap.isTexture&&(i.gradientMap=this.gradientMap.toJSON(e).uuid),this.transmission!==void 0&&(i.transmission=this.transmission),this.transmissionMap&&this.transmissionMap.isTexture&&(i.transmissionMap=this.transmissionMap.toJSON(e).uuid),this.thickness!==void 0&&(i.thickness=this.thickness),this.thicknessMap&&this.thicknessMap.isTexture&&(i.thicknessMap=this.thicknessMap.toJSON(e).uuid),this.attenuationDistance!==void 0&&this.attenuationDistance!==1/0&&(i.attenuationDistance=this.attenuationDistance),this.attenuationColor!==void 0&&(i.attenuationColor=this.attenuationColor.getHex()),this.size!==void 0&&(i.size=this.size),this.shadowSide!==null&&(i.shadowSide=this.shadowSide),this.sizeAttenuation!==void 0&&(i.sizeAttenuation=this.sizeAttenuation),this.blending!==ur&&(i.blending=this.blending),this.side!==as&&(i.side=this.side),this.vertexColors===!0&&(i.vertexColors=!0),this.opacity<1&&(i.opacity=this.opacity),this.transparent===!0&&(i.transparent=!0),this.blendSrc!==xc&&(i.blendSrc=this.blendSrc),this.blendDst!==Sc&&(i.blendDst=this.blendDst),this.blendEquation!==bs&&(i.blendEquation=this.blendEquation),this.blendSrcAlpha!==null&&(i.blendSrcAlpha=this.blendSrcAlpha),this.blendDstAlpha!==null&&(i.blendDstAlpha=this.blendDstAlpha),this.blendEquationAlpha!==null&&(i.blendEquationAlpha=this.blendEquationAlpha),this.blendColor&&this.blendColor.isColor&&(i.blendColor=this.blendColor.getHex()),this.blendAlpha!==0&&(i.blendAlpha=this.blendAlpha),this.depthFunc!==vr&&(i.depthFunc=this.depthFunc),this.depthTest===!1&&(i.depthTest=this.depthTest),this.depthWrite===!1&&(i.depthWrite=this.depthWrite),this.colorWrite===!1&&(i.colorWrite=this.colorWrite),this.stencilWriteMask!==255&&(i.stencilWriteMask=this.stencilWriteMask),this.stencilFunc!==Ef&&(i.stencilFunc=this.stencilFunc),this.stencilRef!==0&&(i.stencilRef=this.stencilRef),this.stencilFuncMask!==255&&(i.stencilFuncMask=this.stencilFuncMask),this.stencilFail!==Vs&&(i.stencilFail=this.stencilFail),this.stencilZFail!==Vs&&(i.stencilZFail=this.stencilZFail),this.stencilZPass!==Vs&&(i.stencilZPass=this.stencilZPass),this.stencilWrite===!0&&(i.stencilWrite=this.stencilWrite),this.rotation!==void 0&&this.rotation!==0&&(i.rotation=this.rotation),this.polygonOffset===!0&&(i.polygonOffset=!0),this.polygonOffsetFactor!==0&&(i.polygonOffsetFactor=this.polygonOffsetFactor),this.polygonOffsetUnits!==0&&(i.polygonOffsetUnits=this.polygonOffsetUnits),this.linewidth!==void 0&&this.linewidth!==1&&(i.linewidth=this.linewidth),this.dashSize!==void 0&&(i.dashSize=this.dashSize),this.gapSize!==void 0&&(i.gapSize=this.gapSize),this.scale!==void 0&&(i.scale=this.scale),this.dithering===!0&&(i.dithering=!0),this.alphaTest>0&&(i.alphaTest=this.alphaTest),this.alphaHash===!0&&(i.alphaHash=!0),this.alphaToCoverage===!0&&(i.alphaToCoverage=!0),this.premultipliedAlpha===!0&&(i.premultipliedAlpha=!0),this.forceSinglePass===!0&&(i.forceSinglePass=!0),this.allowOverride===!1&&(i.allowOverride=!1),this.wireframe===!0&&(i.wireframe=!0),this.wireframeLinewidth>1&&(i.wireframeLinewidth=this.wireframeLinewidth),this.wireframeLinecap!=="round"&&(i.wireframeLinecap=this.wireframeLinecap),this.wireframeLinejoin!=="round"&&(i.wireframeLinejoin=this.wireframeLinejoin),this.flatShading===!0&&(i.flatShading=!0),this.visible===!1&&(i.visible=!1),this.toneMapped===!1&&(i.toneMapped=!1),this.fog===!1&&(i.fog=!1),Object.keys(this.userData).length>0&&(i.userData=this.userData);function s(r){const o=[];for(const a in r){const l=r[a];delete l.metadata,o.push(l)}return o}if(n){const r=s(e.textures),o=s(e.images);r.length>0&&(i.textures=r),o.length>0&&(i.images=o)}return i}clone(){return new this.constructor().copy(this)}copy(e){this.name=e.name,this.blending=e.blending,this.side=e.side,this.vertexColors=e.vertexColors,this.opacity=e.opacity,this.transparent=e.transparent,this.blendSrc=e.blendSrc,this.blendDst=e.blendDst,this.blendEquation=e.blendEquation,this.blendSrcAlpha=e.blendSrcAlpha,this.blendDstAlpha=e.blendDstAlpha,this.blendEquationAlpha=e.blendEquationAlpha,this.blendColor.copy(e.blendColor),this.blendAlpha=e.blendAlpha,this.depthFunc=e.depthFunc,this.depthTest=e.depthTest,this.depthWrite=e.depthWrite,this.stencilWriteMask=e.stencilWriteMask,this.stencilFunc=e.stencilFunc,this.stencilRef=e.stencilRef,this.stencilFuncMask=e.stencilFuncMask,this.stencilFail=e.stencilFail,this.stencilZFail=e.stencilZFail,this.stencilZPass=e.stencilZPass,this.stencilWrite=e.stencilWrite;const n=e.clippingPlanes;let i=null;if(n!==null){const s=n.length;i=new Array(s);for(let r=0;r!==s;++r)i[r]=n[r].clone()}return this.clippingPlanes=i,this.clipIntersection=e.clipIntersection,this.clipShadows=e.clipShadows,this.shadowSide=e.shadowSide,this.colorWrite=e.colorWrite,this.precision=e.precision,this.polygonOffset=e.polygonOffset,this.polygonOffsetFactor=e.polygonOffsetFactor,this.polygonOffsetUnits=e.polygonOffsetUnits,this.dithering=e.dithering,this.alphaTest=e.alphaTest,this.alphaHash=e.alphaHash,this.alphaToCoverage=e.alphaToCoverage,this.premultipliedAlpha=e.premultipliedAlpha,this.forceSinglePass=e.forceSinglePass,this.allowOverride=e.allowOverride,this.visible=e.visible,this.toneMapped=e.toneMapped,this.userData=JSON.parse(JSON.stringify(e.userData)),this}dispose(){this.dispatchEvent({type:"dispose"})}set needsUpdate(e){e===!0&&this.version++}}const Si=new te,kl=new te,ko=new te,ji=new te,Vl=new te,Vo=new te,zl=new te;class BM{constructor(e=new te,n=new te(0,0,-1)){this.origin=e,this.direction=n}set(e,n){return this.origin.copy(e),this.direction.copy(n),this}copy(e){return this.origin.copy(e.origin),this.direction.copy(e.direction),this}at(e,n){return n.copy(this.origin).addScaledVector(this.direction,e)}lookAt(e){return this.direction.copy(e).sub(this.origin).normalize(),this}recast(e){return this.origin.copy(this.at(e,Si)),this}closestPointToPoint(e,n){n.subVectors(e,this.origin);const i=n.dot(this.direction);return i<0?n.copy(this.origin):n.copy(this.origin).addScaledVector(this.direction,i)}distanceToPoint(e){return Math.sqrt(this.distanceSqToPoint(e))}distanceSqToPoint(e){const n=Si.subVectors(e,this.origin).dot(this.direction);return n<0?this.origin.distanceToSquared(e):(Si.copy(this.origin).addScaledVector(this.direction,n),Si.distanceToSquared(e))}distanceSqToSegment(e,n,i,s){kl.copy(e).add(n).multiplyScalar(.5),ko.copy(n).sub(e).normalize(),ji.copy(this.origin).sub(kl);const r=e.distanceTo(n)*.5,o=-this.direction.dot(ko),a=ji.dot(this.direction),l=-ji.dot(ko),c=ji.lengthSq(),u=Math.abs(1-o*o);let f,d,p,g;if(u>0)if(f=o*l-a,d=o*a-l,g=r*u,f>=0)if(d>=-g)if(d<=g){const M=1/u;f*=M,d*=M,p=f*(f+o*d+2*a)+d*(o*f+d+2*l)+c}else d=r,f=Math.max(0,-(o*d+a)),p=-f*f+d*(d+2*l)+c;else d=-r,f=Math.max(0,-(o*d+a)),p=-f*f+d*(d+2*l)+c;else d<=-g?(f=Math.max(0,-(-o*r+a)),d=f>0?-r:Math.min(Math.max(-r,-l),r),p=-f*f+d*(d+2*l)+c):d<=g?(f=0,d=Math.min(Math.max(-r,-l),r),p=d*(d+2*l)+c):(f=Math.max(0,-(o*r+a)),d=f>0?r:Math.min(Math.max(-r,-l),r),p=-f*f+d*(d+2*l)+c);else d=o>0?-r:r,f=Math.max(0,-(o*d+a)),p=-f*f+d*(d+2*l)+c;return i&&i.copy(this.origin).addScaledVector(this.direction,f),s&&s.copy(kl).addScaledVector(ko,d),p}intersectSphere(e,n){Si.subVectors(e.center,this.origin);const i=Si.dot(this.direction),s=Si.dot(Si)-i*i,r=e.radius*e.radius;if(s>r)return null;const o=Math.sqrt(r-s),a=i-o,l=i+o;return l<0?null:a<0?this.at(l,n):this.at(a,n)}intersectsSphere(e){return e.radius<0?!1:this.distanceSqToPoint(e.center)<=e.radius*e.radius}distanceToPlane(e){const n=e.normal.dot(this.direction);if(n===0)return e.distanceToPoint(this.origin)===0?0:null;const i=-(this.origin.dot(e.normal)+e.constant)/n;return i>=0?i:null}intersectPlane(e,n){const i=this.distanceToPlane(e);return i===null?null:this.at(i,n)}intersectsPlane(e){const n=e.distanceToPoint(this.origin);return n===0||e.normal.dot(this.direction)*n<0}intersectBox(e,n){let i,s,r,o,a,l;const c=1/this.direction.x,u=1/this.direction.y,f=1/this.direction.z,d=this.origin;return c>=0?(i=(e.min.x-d.x)*c,s=(e.max.x-d.x)*c):(i=(e.max.x-d.x)*c,s=(e.min.x-d.x)*c),u>=0?(r=(e.min.y-d.y)*u,o=(e.max.y-d.y)*u):(r=(e.max.y-d.y)*u,o=(e.min.y-d.y)*u),i>o||r>s||((r>i||isNaN(i))&&(i=r),(o<s||isNaN(s))&&(s=o),f>=0?(a=(e.min.z-d.z)*f,l=(e.max.z-d.z)*f):(a=(e.max.z-d.z)*f,l=(e.min.z-d.z)*f),i>l||a>s)||((a>i||i!==i)&&(i=a),(l<s||s!==s)&&(s=l),s<0)?null:this.at(i>=0?i:s,n)}intersectsBox(e){return this.intersectBox(e,Si)!==null}intersectTriangle(e,n,i,s,r){Vl.subVectors(n,e),Vo.subVectors(i,e),zl.crossVectors(Vl,Vo);let o=this.direction.dot(zl),a;if(o>0){if(s)return null;a=1}else if(o<0)a=-1,o=-o;else return null;ji.subVectors(this.origin,e);const l=a*this.direction.dot(Vo.crossVectors(ji,Vo));if(l<0)return null;const c=a*this.direction.dot(Vl.cross(ji));if(c<0||l+c>o)return null;const u=-a*ji.dot(zl);return u<0?null:this.at(u/o,r)}applyMatrix4(e){return this.origin.applyMatrix4(e),this.direction.transformDirection(e),this}equals(e){return e.origin.equals(this.origin)&&e.direction.equals(this.direction)}clone(){return new this.constructor().copy(this)}}class sr extends bo{constructor(e){super(),this.isMeshBasicMaterial=!0,this.type="MeshBasicMaterial",this.color=new _t(16777215),this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new ls,this.combine=Nu,this.reflectivity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.specularMap=e.specularMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.combine=e.combine,this.reflectivity=e.reflectivity,this.refractionRatio=e.refractionRatio,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.fog=e.fog,this}}const zf=new $t,_s=new BM,zo=new $u,Gf=new te,Go=new te,Ho=new te,Wo=new te,Gl=new te,$o=new te,Hf=new te,Xo=new te;class Jt extends cn{constructor(e=new $n,n=new sr){super(),this.isMesh=!0,this.type="Mesh",this.geometry=e,this.material=n,this.morphTargetDictionary=void 0,this.morphTargetInfluences=void 0,this.count=1,this.updateMorphTargets()}copy(e,n){return super.copy(e,n),e.morphTargetInfluences!==void 0&&(this.morphTargetInfluences=e.morphTargetInfluences.slice()),e.morphTargetDictionary!==void 0&&(this.morphTargetDictionary=Object.assign({},e.morphTargetDictionary)),this.material=Array.isArray(e.material)?e.material.slice():e.material,this.geometry=e.geometry,this}updateMorphTargets(){const n=this.geometry.morphAttributes,i=Object.keys(n);if(i.length>0){const s=n[i[0]];if(s!==void 0){this.morphTargetInfluences=[],this.morphTargetDictionary={};for(let r=0,o=s.length;r<o;r++){const a=s[r].name||String(r);this.morphTargetInfluences.push(0),this.morphTargetDictionary[a]=r}}}}getVertexPosition(e,n){const i=this.geometry,s=i.attributes.position,r=i.morphAttributes.position,o=i.morphTargetsRelative;n.fromBufferAttribute(s,e);const a=this.morphTargetInfluences;if(r&&a){$o.set(0,0,0);for(let l=0,c=r.length;l<c;l++){const u=a[l],f=r[l];u!==0&&(Gl.fromBufferAttribute(f,e),o?$o.addScaledVector(Gl,u):$o.addScaledVector(Gl.sub(n),u))}n.add($o)}return n}raycast(e,n){const i=this.geometry,s=this.material,r=this.matrixWorld;s!==void 0&&(i.boundingSphere===null&&i.computeBoundingSphere(),zo.copy(i.boundingSphere),zo.applyMatrix4(r),_s.copy(e.ray).recast(e.near),!(zo.containsPoint(_s.origin)===!1&&(_s.intersectSphere(zo,Gf)===null||_s.origin.distanceToSquared(Gf)>(e.far-e.near)**2))&&(zf.copy(r).invert(),_s.copy(e.ray).applyMatrix4(zf),!(i.boundingBox!==null&&_s.intersectsBox(i.boundingBox)===!1)&&this._computeIntersections(e,n,_s)))}_computeIntersections(e,n,i){let s;const r=this.geometry,o=this.material,a=r.index,l=r.attributes.position,c=r.attributes.uv,u=r.attributes.uv1,f=r.attributes.normal,d=r.groups,p=r.drawRange;if(a!==null)if(Array.isArray(o))for(let g=0,M=d.length;g<M;g++){const _=d[g],m=o[_.materialIndex],v=Math.max(_.start,p.start),w=Math.min(a.count,Math.min(_.start+_.count,p.start+p.count));for(let b=v,L=w;b<L;b+=3){const C=a.getX(b),T=a.getX(b+1),x=a.getX(b+2);s=qo(this,m,e,i,c,u,f,C,T,x),s&&(s.faceIndex=Math.floor(b/3),s.face.materialIndex=_.materialIndex,n.push(s))}}else{const g=Math.max(0,p.start),M=Math.min(a.count,p.start+p.count);for(let _=g,m=M;_<m;_+=3){const v=a.getX(_),w=a.getX(_+1),b=a.getX(_+2);s=qo(this,o,e,i,c,u,f,v,w,b),s&&(s.faceIndex=Math.floor(_/3),n.push(s))}}else if(l!==void 0)if(Array.isArray(o))for(let g=0,M=d.length;g<M;g++){const _=d[g],m=o[_.materialIndex],v=Math.max(_.start,p.start),w=Math.min(l.count,Math.min(_.start+_.count,p.start+p.count));for(let b=v,L=w;b<L;b+=3){const C=b,T=b+1,x=b+2;s=qo(this,m,e,i,c,u,f,C,T,x),s&&(s.faceIndex=Math.floor(b/3),s.face.materialIndex=_.materialIndex,n.push(s))}}else{const g=Math.max(0,p.start),M=Math.min(l.count,p.start+p.count);for(let _=g,m=M;_<m;_+=3){const v=_,w=_+1,b=_+2;s=qo(this,o,e,i,c,u,f,v,w,b),s&&(s.faceIndex=Math.floor(_/3),n.push(s))}}}}function kM(t,e,n,i,s,r,o,a){let l;if(e.side===xn?l=i.intersectTriangle(o,r,s,!0,a):l=i.intersectTriangle(s,r,o,e.side===as,a),l===null)return null;Xo.copy(a),Xo.applyMatrix4(t.matrixWorld);const c=n.ray.origin.distanceTo(Xo);return c<n.near||c>n.far?null:{distance:c,point:Xo.clone(),object:t}}function qo(t,e,n,i,s,r,o,a,l,c){t.getVertexPosition(a,Go),t.getVertexPosition(l,Ho),t.getVertexPosition(c,Wo);const u=kM(t,e,n,i,Go,Ho,Wo,Hf);if(u){const f=new te;On.getBarycoord(Hf,Go,Ho,Wo,f),s&&(u.uv=On.getInterpolatedAttribute(s,a,l,c,f,new xt)),r&&(u.uv1=On.getInterpolatedAttribute(r,a,l,c,f,new xt)),o&&(u.normal=On.getInterpolatedAttribute(o,a,l,c,f,new te),u.normal.dot(i.direction)>0&&u.normal.multiplyScalar(-1));const d={a,b:l,c,normal:new te,materialIndex:0};On.getNormal(Go,Ho,Wo,d.normal),u.face=d,u.barycoord=f}return u}class VM extends _n{constructor(e=null,n=1,i=1,s,r,o,a,l,c=en,u=en,f,d){super(null,o,a,l,c,u,s,r,f,d),this.isDataTexture=!0,this.image={data:e,width:n,height:i},this.generateMipmaps=!1,this.flipY=!1,this.unpackAlignment=1}}const Hl=new te,zM=new te,GM=new ot;class Ss{constructor(e=new te(1,0,0),n=0){this.isPlane=!0,this.normal=e,this.constant=n}set(e,n){return this.normal.copy(e),this.constant=n,this}setComponents(e,n,i,s){return this.normal.set(e,n,i),this.constant=s,this}setFromNormalAndCoplanarPoint(e,n){return this.normal.copy(e),this.constant=-n.dot(this.normal),this}setFromCoplanarPoints(e,n,i){const s=Hl.subVectors(i,n).cross(zM.subVectors(e,n)).normalize();return this.setFromNormalAndCoplanarPoint(s,e),this}copy(e){return this.normal.copy(e.normal),this.constant=e.constant,this}normalize(){const e=1/this.normal.length();return this.normal.multiplyScalar(e),this.constant*=e,this}negate(){return this.constant*=-1,this.normal.negate(),this}distanceToPoint(e){return this.normal.dot(e)+this.constant}distanceToSphere(e){return this.distanceToPoint(e.center)-e.radius}projectPoint(e,n){return n.copy(e).addScaledVector(this.normal,-this.distanceToPoint(e))}intersectLine(e,n,i=!0){const s=e.delta(Hl),r=this.normal.dot(s);if(r===0)return this.distanceToPoint(e.start)===0?n.copy(e.start):null;const o=-(e.start.dot(this.normal)+this.constant)/r;return i===!0&&(o<0||o>1)?null:n.copy(e.start).addScaledVector(s,o)}intersectsLine(e){const n=this.distanceToPoint(e.start),i=this.distanceToPoint(e.end);return n<0&&i>0||i<0&&n>0}intersectsBox(e){return e.intersectsPlane(this)}intersectsSphere(e){return e.intersectsPlane(this)}coplanarPoint(e){return e.copy(this.normal).multiplyScalar(-this.constant)}applyMatrix4(e,n){const i=n||GM.getNormalMatrix(e),s=this.coplanarPoint(Hl).applyMatrix4(e),r=this.normal.applyMatrix3(i).normalize();return this.constant=-s.dot(r),this}translate(e){return this.constant-=e.dot(this.normal),this}equals(e){return e.normal.equals(this.normal)&&e.constant===this.constant}clone(){return new this.constructor().copy(this)}}const vs=new $u,HM=new xt(.5,.5),Yo=new te;class Xu{constructor(e=new Ss,n=new Ss,i=new Ss,s=new Ss,r=new Ss,o=new Ss){this.planes=[e,n,i,s,r,o]}set(e,n,i,s,r,o){const a=this.planes;return a[0].copy(e),a[1].copy(n),a[2].copy(i),a[3].copy(s),a[4].copy(r),a[5].copy(o),this}copy(e){const n=this.planes;for(let i=0;i<6;i++)n[i].copy(e.planes[i]);return this}setFromProjectionMatrix(e,n=oi,i=!1){const s=this.planes,r=e.elements,o=r[0],a=r[1],l=r[2],c=r[3],u=r[4],f=r[5],d=r[6],p=r[7],g=r[8],M=r[9],_=r[10],m=r[11],v=r[12],w=r[13],b=r[14],L=r[15];if(s[0].setComponents(c-o,p-u,m-g,L-v).normalize(),s[1].setComponents(c+o,p+u,m+g,L+v).normalize(),s[2].setComponents(c+a,p+f,m+M,L+w).normalize(),s[3].setComponents(c-a,p-f,m-M,L-w).normalize(),i)s[4].setComponents(l,d,_,b).normalize(),s[5].setComponents(c-l,p-d,m-_,L-b).normalize();else if(s[4].setComponents(c-l,p-d,m-_,L-b).normalize(),n===oi)s[5].setComponents(c+l,p+d,m+_,L+b).normalize();else if(n===go)s[5].setComponents(l,d,_,b).normalize();else throw new Error("THREE.Frustum.setFromProjectionMatrix(): Invalid coordinate system: "+n);return this}intersectsObject(e){if(e.boundingSphere!==void 0)e.boundingSphere===null&&e.computeBoundingSphere(),vs.copy(e.boundingSphere).applyMatrix4(e.matrixWorld);else{const n=e.geometry;n.boundingSphere===null&&n.computeBoundingSphere(),vs.copy(n.boundingSphere).applyMatrix4(e.matrixWorld)}return this.intersectsSphere(vs)}intersectsSprite(e){vs.center.set(0,0,0);const n=HM.distanceTo(e.center);return vs.radius=.7071067811865476+n,vs.applyMatrix4(e.matrixWorld),this.intersectsSphere(vs)}intersectsSphere(e){const n=this.planes,i=e.center,s=-e.radius;for(let r=0;r<6;r++)if(n[r].distanceToPoint(i)<s)return!1;return!0}intersectsBox(e){const n=this.planes;for(let i=0;i<6;i++){const s=n[i];if(Yo.x=s.normal.x>0?e.max.x:e.min.x,Yo.y=s.normal.y>0?e.max.y:e.min.y,Yo.z=s.normal.z>0?e.max.z:e.min.z,s.distanceToPoint(Yo)<0)return!1}return!0}containsPoint(e){const n=this.planes;for(let i=0;i<6;i++)if(n[i].distanceToPoint(e)<0)return!1;return!0}clone(){return new this.constructor().copy(this)}}class Fm extends _n{constructor(e=[],n=Ls,i,s,r,o,a,l,c,u){super(e,n,i,s,r,o,a,l,c,u),this.isCubeTexture=!0,this.flipY=!1}get images(){return this.image}set images(e){this.image=e}}class Sr extends _n{constructor(e,n,i=di,s,r,o,a=en,l=en,c,u=Oi,f=1){if(u!==Oi&&u!==ws)throw new Error("DepthTexture format must be either THREE.DepthFormat or THREE.DepthStencilFormat");const d={width:e,height:n,depth:f};super(d,s,r,o,a,l,u,i,c),this.isDepthTexture=!0,this.flipY=!1,this.generateMipmaps=!1,this.compareFunction=null}copy(e){return super.copy(e),this.source=new Wu(Object.assign({},e.image)),this.compareFunction=e.compareFunction,this}toJSON(e){const n=super.toJSON(e);return this.compareFunction!==null&&(n.compareFunction=this.compareFunction),n}}class WM extends Sr{constructor(e,n=di,i=Ls,s,r,o=en,a=en,l,c=Oi){const u={width:e,height:e,depth:1},f=[u,u,u,u,u,u];super(e,e,n,i,s,r,o,a,l,c),this.image=f,this.isCubeDepthTexture=!0,this.isCubeTexture=!0}get images(){return this.image}set images(e){this.image=e}}class Om extends _n{constructor(e=null){super(),this.sourceTexture=e,this.isExternalTexture=!0}copy(e){return super.copy(e),this.sourceTexture=e.sourceTexture,this}}class Eo extends $n{constructor(e=1,n=1,i=1,s=1,r=1,o=1){super(),this.type="BoxGeometry",this.parameters={width:e,height:n,depth:i,widthSegments:s,heightSegments:r,depthSegments:o};const a=this;s=Math.floor(s),r=Math.floor(r),o=Math.floor(o);const l=[],c=[],u=[],f=[];let d=0,p=0;g("z","y","x",-1,-1,i,n,e,o,r,0),g("z","y","x",1,-1,i,n,-e,o,r,1),g("x","z","y",1,1,e,i,n,s,o,2),g("x","z","y",1,-1,e,i,-n,s,o,3),g("x","y","z",1,-1,e,n,i,s,r,4),g("x","y","z",-1,-1,e,n,-i,s,r,5),this.setIndex(l),this.setAttribute("position",new vn(c,3)),this.setAttribute("normal",new vn(u,3)),this.setAttribute("uv",new vn(f,2));function g(M,_,m,v,w,b,L,C,T,x,E){const V=b/T,D=L/x,F=b/2,Z=L/2,ee=C/2,G=T+1,q=x+1;let k=0,I=0;const R=new te;for(let re=0;re<q;re++){const Me=re*D-Z;for(let he=0;he<G;he++){const He=he*V-F;R[M]=He*v,R[_]=Me*w,R[m]=ee,c.push(R.x,R.y,R.z),R[M]=0,R[_]=0,R[m]=C>0?1:-1,u.push(R.x,R.y,R.z),f.push(he/T),f.push(1-re/x),k+=1}}for(let re=0;re<x;re++)for(let Me=0;Me<T;Me++){const he=d+Me+G*re,He=d+Me+G*(re+1),rt=d+(Me+1)+G*(re+1),Ke=d+(Me+1)+G*re;l.push(he,He,Ke),l.push(He,rt,Ke),I+=6}a.addGroup(p,I,E),p+=I,d+=k}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Eo(e.width,e.height,e.depth,e.widthSegments,e.heightSegments,e.depthSegments)}}class fr extends $n{constructor(e=1,n=1,i=1,s=32,r=1,o=!1,a=0,l=Math.PI*2){super(),this.type="CylinderGeometry",this.parameters={radiusTop:e,radiusBottom:n,height:i,radialSegments:s,heightSegments:r,openEnded:o,thetaStart:a,thetaLength:l};const c=this;s=Math.floor(s),r=Math.floor(r);const u=[],f=[],d=[],p=[];let g=0;const M=[],_=i/2;let m=0;v(),o===!1&&(e>0&&w(!0),n>0&&w(!1)),this.setIndex(u),this.setAttribute("position",new vn(f,3)),this.setAttribute("normal",new vn(d,3)),this.setAttribute("uv",new vn(p,2));function v(){const b=new te,L=new te;let C=0;const T=(n-e)/i;for(let x=0;x<=r;x++){const E=[],V=x/r,D=V*(n-e)+e;for(let F=0;F<=s;F++){const Z=F/s,ee=Z*l+a,G=Math.sin(ee),q=Math.cos(ee);L.x=D*G,L.y=-V*i+_,L.z=D*q,f.push(L.x,L.y,L.z),b.set(G,T,q).normalize(),d.push(b.x,b.y,b.z),p.push(Z,1-V),E.push(g++)}M.push(E)}for(let x=0;x<s;x++)for(let E=0;E<r;E++){const V=M[E][x],D=M[E+1][x],F=M[E+1][x+1],Z=M[E][x+1];(e>0||E!==0)&&(u.push(V,D,Z),C+=3),(n>0||E!==r-1)&&(u.push(D,F,Z),C+=3)}c.addGroup(m,C,0),m+=C}function w(b){const L=g,C=new xt,T=new te;let x=0;const E=b===!0?e:n,V=b===!0?1:-1;for(let F=1;F<=s;F++)f.push(0,_*V,0),d.push(0,V,0),p.push(.5,.5),g++;const D=g;for(let F=0;F<=s;F++){const ee=F/s*l+a,G=Math.cos(ee),q=Math.sin(ee);T.x=E*q,T.y=_*V,T.z=E*G,f.push(T.x,T.y,T.z),d.push(0,V,0),C.x=G*.5+.5,C.y=q*.5*V+.5,p.push(C.x,C.y),g++}for(let F=0;F<s;F++){const Z=L+F,ee=D+F;b===!0?u.push(ee,ee+1,Z):u.push(ee+1,ee,Z),x+=3}c.addGroup(m,x,b===!0?1:2),m+=x}}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new fr(e.radiusTop,e.radiusBottom,e.height,e.radialSegments,e.heightSegments,e.openEnded,e.thetaStart,e.thetaLength)}}class no extends fr{constructor(e=1,n=1,i=32,s=1,r=!1,o=0,a=Math.PI*2){super(0,e,n,i,s,r,o,a),this.type="ConeGeometry",this.parameters={radius:e,height:n,radialSegments:i,heightSegments:s,openEnded:r,thetaStart:o,thetaLength:a}}static fromJSON(e){return new no(e.radius,e.height,e.radialSegments,e.heightSegments,e.openEnded,e.thetaStart,e.thetaLength)}}class Ya extends $n{constructor(e=1,n=1,i=1,s=1){super(),this.type="PlaneGeometry",this.parameters={width:e,height:n,widthSegments:i,heightSegments:s};const r=e/2,o=n/2,a=Math.floor(i),l=Math.floor(s),c=a+1,u=l+1,f=e/a,d=n/l,p=[],g=[],M=[],_=[];for(let m=0;m<u;m++){const v=m*d-o;for(let w=0;w<c;w++){const b=w*f-r;g.push(b,-v,0),M.push(0,0,1),_.push(w/a),_.push(1-m/l)}}for(let m=0;m<l;m++)for(let v=0;v<a;v++){const w=v+c*m,b=v+c*(m+1),L=v+1+c*(m+1),C=v+1+c*m;p.push(w,b,C),p.push(b,L,C)}this.setIndex(p),this.setAttribute("position",new vn(g,3)),this.setAttribute("normal",new vn(M,3)),this.setAttribute("uv",new vn(_,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Ya(e.width,e.height,e.widthSegments,e.heightSegments)}}class Ta extends $n{constructor(e=1,n=32,i=16,s=0,r=Math.PI*2,o=0,a=Math.PI){super(),this.type="SphereGeometry",this.parameters={radius:e,widthSegments:n,heightSegments:i,phiStart:s,phiLength:r,thetaStart:o,thetaLength:a},n=Math.max(3,Math.floor(n)),i=Math.max(2,Math.floor(i));const l=Math.min(o+a,Math.PI);let c=0;const u=[],f=new te,d=new te,p=[],g=[],M=[],_=[];for(let m=0;m<=i;m++){const v=[],w=m/i;let b=0;m===0&&o===0?b=.5/n:m===i&&l===Math.PI&&(b=-.5/n);for(let L=0;L<=n;L++){const C=L/n;f.x=-e*Math.cos(s+C*r)*Math.sin(o+w*a),f.y=e*Math.cos(o+w*a),f.z=e*Math.sin(s+C*r)*Math.sin(o+w*a),g.push(f.x,f.y,f.z),d.copy(f).normalize(),M.push(d.x,d.y,d.z),_.push(C+b,1-w),v.push(c++)}u.push(v)}for(let m=0;m<i;m++)for(let v=0;v<n;v++){const w=u[m][v+1],b=u[m][v],L=u[m+1][v],C=u[m+1][v+1];(m!==0||o>0)&&p.push(w,b,C),(m!==i-1||l<Math.PI)&&p.push(b,L,C)}this.setIndex(p),this.setAttribute("position",new vn(g,3)),this.setAttribute("normal",new vn(M,3)),this.setAttribute("uv",new vn(_,2))}copy(e){return super.copy(e),this.parameters=Object.assign({},e.parameters),this}static fromJSON(e){return new Ta(e.radius,e.widthSegments,e.heightSegments,e.phiStart,e.phiLength,e.thetaStart,e.thetaLength)}}function Mr(t){const e={};for(const n in t){e[n]={};for(const i in t[n]){const s=t[n][i];if(Wf(s))s.isRenderTargetTexture?(tt("UniformsUtils: Textures of render targets cannot be cloned via cloneUniforms() or mergeUniforms()."),e[n][i]=null):e[n][i]=s.clone();else if(Array.isArray(s))if(Wf(s[0])){const r=[];for(let o=0,a=s.length;o<a;o++)r[o]=s[o].clone();e[n][i]=r}else e[n][i]=s.slice();else e[n][i]=s}}return e}function fn(t){const e={};for(let n=0;n<t.length;n++){const i=Mr(t[n]);for(const s in i)e[s]=i[s]}return e}function Wf(t){return t&&(t.isColor||t.isMatrix3||t.isMatrix4||t.isVector2||t.isVector3||t.isVector4||t.isTexture||t.isQuaternion)}function $M(t){const e=[];for(let n=0;n<t.length;n++)e.push(t[n].clone());return e}function Bm(t){const e=t.getRenderTarget();return e===null?t.outputColorSpace:e.isXRRenderTarget===!0?e.texture.colorSpace:ht.workingColorSpace}const XM={clone:Mr,merge:fn};var qM=`void main() {
	gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
}`,YM=`void main() {
	gl_FragColor = vec4( 1.0, 0.0, 0.0, 1.0 );
}`;class fi extends bo{constructor(e){super(),this.isShaderMaterial=!0,this.type="ShaderMaterial",this.defines={},this.uniforms={},this.uniformsGroups=[],this.vertexShader=qM,this.fragmentShader=YM,this.linewidth=1,this.wireframe=!1,this.wireframeLinewidth=1,this.fog=!1,this.lights=!1,this.clipping=!1,this.forceSinglePass=!0,this.extensions={clipCullDistance:!1,multiDraw:!1},this.defaultAttributeValues={color:[1,1,1],uv:[0,0],uv1:[0,0]},this.index0AttributeName=void 0,this.uniformsNeedUpdate=!1,this.glslVersion=null,e!==void 0&&this.setValues(e)}copy(e){return super.copy(e),this.fragmentShader=e.fragmentShader,this.vertexShader=e.vertexShader,this.uniforms=Mr(e.uniforms),this.uniformsGroups=$M(e.uniformsGroups),this.defines=Object.assign({},e.defines),this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.fog=e.fog,this.lights=e.lights,this.clipping=e.clipping,this.extensions=Object.assign({},e.extensions),this.glslVersion=e.glslVersion,this.defaultAttributeValues=Object.assign({},e.defaultAttributeValues),this.index0AttributeName=e.index0AttributeName,this.uniformsNeedUpdate=e.uniformsNeedUpdate,this}toJSON(e){const n=super.toJSON(e);n.glslVersion=this.glslVersion,n.uniforms={};for(const s in this.uniforms){const o=this.uniforms[s].value;o&&o.isTexture?n.uniforms[s]={type:"t",value:o.toJSON(e).uuid}:o&&o.isColor?n.uniforms[s]={type:"c",value:o.getHex()}:o&&o.isVector2?n.uniforms[s]={type:"v2",value:o.toArray()}:o&&o.isVector3?n.uniforms[s]={type:"v3",value:o.toArray()}:o&&o.isVector4?n.uniforms[s]={type:"v4",value:o.toArray()}:o&&o.isMatrix3?n.uniforms[s]={type:"m3",value:o.toArray()}:o&&o.isMatrix4?n.uniforms[s]={type:"m4",value:o.toArray()}:n.uniforms[s]={value:o}}Object.keys(this.defines).length>0&&(n.defines=this.defines),n.vertexShader=this.vertexShader,n.fragmentShader=this.fragmentShader,n.lights=this.lights,n.clipping=this.clipping;const i={};for(const s in this.extensions)this.extensions[s]===!0&&(i[s]=!0);return Object.keys(i).length>0&&(n.extensions=i),n}}class jM extends fi{constructor(e){super(e),this.isRawShaderMaterial=!0,this.type="RawShaderMaterial"}}class KM extends bo{constructor(e){super(),this.isMeshPhongMaterial=!0,this.type="MeshPhongMaterial",this.color=new _t(16777215),this.specular=new _t(1118481),this.shininess=30,this.map=null,this.lightMap=null,this.lightMapIntensity=1,this.aoMap=null,this.aoMapIntensity=1,this.emissive=new _t(0),this.emissiveIntensity=1,this.emissiveMap=null,this.bumpMap=null,this.bumpScale=1,this.normalMap=null,this.normalMapType=ou,this.normalScale=new xt(1,1),this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.specularMap=null,this.alphaMap=null,this.envMap=null,this.envMapRotation=new ls,this.combine=Nu,this.reflectivity=1,this.envMapIntensity=1,this.refractionRatio=.98,this.wireframe=!1,this.wireframeLinewidth=1,this.wireframeLinecap="round",this.wireframeLinejoin="round",this.flatShading=!1,this.fog=!0,this.setValues(e)}copy(e){return super.copy(e),this.color.copy(e.color),this.specular.copy(e.specular),this.shininess=e.shininess,this.map=e.map,this.lightMap=e.lightMap,this.lightMapIntensity=e.lightMapIntensity,this.aoMap=e.aoMap,this.aoMapIntensity=e.aoMapIntensity,this.emissive.copy(e.emissive),this.emissiveMap=e.emissiveMap,this.emissiveIntensity=e.emissiveIntensity,this.bumpMap=e.bumpMap,this.bumpScale=e.bumpScale,this.normalMap=e.normalMap,this.normalMapType=e.normalMapType,this.normalScale.copy(e.normalScale),this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.specularMap=e.specularMap,this.alphaMap=e.alphaMap,this.envMap=e.envMap,this.envMapRotation.copy(e.envMapRotation),this.combine=e.combine,this.reflectivity=e.reflectivity,this.envMapIntensity=e.envMapIntensity,this.refractionRatio=e.refractionRatio,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this.wireframeLinecap=e.wireframeLinecap,this.wireframeLinejoin=e.wireframeLinejoin,this.flatShading=e.flatShading,this.fog=e.fog,this}}class ZM extends bo{constructor(e){super(),this.isMeshDepthMaterial=!0,this.type="MeshDepthMaterial",this.depthPacking=XS,this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.wireframe=!1,this.wireframeLinewidth=1,this.setValues(e)}copy(e){return super.copy(e),this.depthPacking=e.depthPacking,this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this.wireframe=e.wireframe,this.wireframeLinewidth=e.wireframeLinewidth,this}}class JM extends bo{constructor(e){super(),this.isMeshDistanceMaterial=!0,this.type="MeshDistanceMaterial",this.map=null,this.alphaMap=null,this.displacementMap=null,this.displacementScale=1,this.displacementBias=0,this.setValues(e)}copy(e){return super.copy(e),this.map=e.map,this.alphaMap=e.alphaMap,this.displacementMap=e.displacementMap,this.displacementScale=e.displacementScale,this.displacementBias=e.displacementBias,this}}class km extends cn{constructor(e,n=1){super(),this.isLight=!0,this.type="Light",this.color=new _t(e),this.intensity=n}dispose(){this.dispatchEvent({type:"dispose"})}copy(e,n){return super.copy(e,n),this.color.copy(e.color),this.intensity=e.intensity,this}toJSON(e){const n=super.toJSON(e);return n.object.color=this.color.getHex(),n.object.intensity=this.intensity,n}}const Wl=new $t,$f=new te,Xf=new te;class QM{constructor(e){this.camera=e,this.intensity=1,this.bias=0,this.biasNode=null,this.normalBias=0,this.radius=1,this.blurSamples=8,this.mapSize=new xt(512,512),this.mapType=Tn,this.map=null,this.mapPass=null,this.matrix=new $t,this.autoUpdate=!0,this.needsUpdate=!1,this._frustum=new Xu,this._frameExtents=new xt(1,1),this._viewportCount=1,this._viewports=[new Bt(0,0,1,1)]}getViewportCount(){return this._viewportCount}getFrustum(){return this._frustum}updateMatrices(e){const n=this.camera,i=this.matrix;$f.setFromMatrixPosition(e.matrixWorld),n.position.copy($f),Xf.setFromMatrixPosition(e.target.matrixWorld),n.lookAt(Xf),n.updateMatrixWorld(),Wl.multiplyMatrices(n.projectionMatrix,n.matrixWorldInverse),this._frustum.setFromProjectionMatrix(Wl,n.coordinateSystem,n.reversedDepth),n.coordinateSystem===go||n.reversedDepth?i.set(.5,0,0,.5,0,.5,0,.5,0,0,1,0,0,0,0,1):i.set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1),i.multiply(Wl)}getViewport(e){return this._viewports[e]}getFrameExtents(){return this._frameExtents}dispose(){this.map&&this.map.dispose(),this.mapPass&&this.mapPass.dispose()}copy(e){return this.camera=e.camera.clone(),this.intensity=e.intensity,this.bias=e.bias,this.radius=e.radius,this.autoUpdate=e.autoUpdate,this.needsUpdate=e.needsUpdate,this.normalBias=e.normalBias,this.blurSamples=e.blurSamples,this.mapSize.copy(e.mapSize),this.biasNode=e.biasNode,this}clone(){return new this.constructor().copy(this)}toJSON(){const e={};return this.intensity!==1&&(e.intensity=this.intensity),this.bias!==0&&(e.bias=this.bias),this.normalBias!==0&&(e.normalBias=this.normalBias),this.radius!==1&&(e.radius=this.radius),(this.mapSize.x!==512||this.mapSize.y!==512)&&(e.mapSize=this.mapSize.toArray()),e.camera=this.camera.toJSON(!1).object,delete e.camera.matrix,e}}const jo=new te,Ko=new Ar,Kn=new te;class Vm extends cn{constructor(){super(),this.isCamera=!0,this.type="Camera",this.matrixWorldInverse=new $t,this.projectionMatrix=new $t,this.projectionMatrixInverse=new $t,this.coordinateSystem=oi,this._reversedDepth=!1}get reversedDepth(){return this._reversedDepth}copy(e,n){return super.copy(e,n),this.matrixWorldInverse.copy(e.matrixWorldInverse),this.projectionMatrix.copy(e.projectionMatrix),this.projectionMatrixInverse.copy(e.projectionMatrixInverse),this.coordinateSystem=e.coordinateSystem,this}getWorldDirection(e){return super.getWorldDirection(e).negate()}updateMatrixWorld(e){super.updateMatrixWorld(e),this.matrixWorld.decompose(jo,Ko,Kn),Kn.x===1&&Kn.y===1&&Kn.z===1?this.matrixWorldInverse.copy(this.matrixWorld).invert():this.matrixWorldInverse.compose(jo,Ko,Kn.set(1,1,1)).invert()}updateWorldMatrix(e,n){super.updateWorldMatrix(e,n),this.matrixWorld.decompose(jo,Ko,Kn),Kn.x===1&&Kn.y===1&&Kn.z===1?this.matrixWorldInverse.copy(this.matrixWorld).invert():this.matrixWorldInverse.compose(jo,Ko,Kn.set(1,1,1)).invert()}clone(){return new this.constructor().copy(this)}}const Ki=new te,qf=new xt,Yf=new xt;class Dn extends Vm{constructor(e=50,n=1,i=.1,s=2e3){super(),this.isPerspectiveCamera=!0,this.type="PerspectiveCamera",this.fov=e,this.zoom=1,this.near=i,this.far=s,this.focus=10,this.aspect=n,this.view=null,this.filmGauge=35,this.filmOffset=0,this.updateProjectionMatrix()}copy(e,n){return super.copy(e,n),this.fov=e.fov,this.zoom=e.zoom,this.near=e.near,this.far=e.far,this.focus=e.focus,this.aspect=e.aspect,this.view=e.view===null?null:Object.assign({},e.view),this.filmGauge=e.filmGauge,this.filmOffset=e.filmOffset,this}setFocalLength(e){const n=.5*this.getFilmHeight()/e;this.fov=_o*2*Math.atan(n),this.updateProjectionMatrix()}getFocalLength(){const e=Math.tan(eo*.5*this.fov);return .5*this.getFilmHeight()/e}getEffectiveFOV(){return _o*2*Math.atan(Math.tan(eo*.5*this.fov)/this.zoom)}getFilmWidth(){return this.filmGauge*Math.min(this.aspect,1)}getFilmHeight(){return this.filmGauge/Math.max(this.aspect,1)}getViewBounds(e,n,i){Ki.set(-1,-1,.5).applyMatrix4(this.projectionMatrixInverse),n.set(Ki.x,Ki.y).multiplyScalar(-e/Ki.z),Ki.set(1,1,.5).applyMatrix4(this.projectionMatrixInverse),i.set(Ki.x,Ki.y).multiplyScalar(-e/Ki.z)}getViewSize(e,n){return this.getViewBounds(e,qf,Yf),n.subVectors(Yf,qf)}setViewOffset(e,n,i,s,r,o){this.aspect=e/n,this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=n,this.view.offsetX=i,this.view.offsetY=s,this.view.width=r,this.view.height=o,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=this.near;let n=e*Math.tan(eo*.5*this.fov)/this.zoom,i=2*n,s=this.aspect*i,r=-.5*s;const o=this.view;if(this.view!==null&&this.view.enabled){const l=o.fullWidth,c=o.fullHeight;r+=o.offsetX*s/l,n-=o.offsetY*i/c,s*=o.width/l,i*=o.height/c}const a=this.filmOffset;a!==0&&(r+=e*a/this.getFilmWidth()),this.projectionMatrix.makePerspective(r,r+s,n,n-i,e,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const n=super.toJSON(e);return n.object.fov=this.fov,n.object.zoom=this.zoom,n.object.near=this.near,n.object.far=this.far,n.object.focus=this.focus,n.object.aspect=this.aspect,this.view!==null&&(n.object.view=Object.assign({},this.view)),n.object.filmGauge=this.filmGauge,n.object.filmOffset=this.filmOffset,n}}class qu extends Vm{constructor(e=-1,n=1,i=1,s=-1,r=.1,o=2e3){super(),this.isOrthographicCamera=!0,this.type="OrthographicCamera",this.zoom=1,this.view=null,this.left=e,this.right=n,this.top=i,this.bottom=s,this.near=r,this.far=o,this.updateProjectionMatrix()}copy(e,n){return super.copy(e,n),this.left=e.left,this.right=e.right,this.top=e.top,this.bottom=e.bottom,this.near=e.near,this.far=e.far,this.zoom=e.zoom,this.view=e.view===null?null:Object.assign({},e.view),this}setViewOffset(e,n,i,s,r,o){this.view===null&&(this.view={enabled:!0,fullWidth:1,fullHeight:1,offsetX:0,offsetY:0,width:1,height:1}),this.view.enabled=!0,this.view.fullWidth=e,this.view.fullHeight=n,this.view.offsetX=i,this.view.offsetY=s,this.view.width=r,this.view.height=o,this.updateProjectionMatrix()}clearViewOffset(){this.view!==null&&(this.view.enabled=!1),this.updateProjectionMatrix()}updateProjectionMatrix(){const e=(this.right-this.left)/(2*this.zoom),n=(this.top-this.bottom)/(2*this.zoom),i=(this.right+this.left)/2,s=(this.top+this.bottom)/2;let r=i-e,o=i+e,a=s+n,l=s-n;if(this.view!==null&&this.view.enabled){const c=(this.right-this.left)/this.view.fullWidth/this.zoom,u=(this.top-this.bottom)/this.view.fullHeight/this.zoom;r+=c*this.view.offsetX,o=r+c*this.view.width,a-=u*this.view.offsetY,l=a-u*this.view.height}this.projectionMatrix.makeOrthographic(r,o,a,l,this.near,this.far,this.coordinateSystem,this.reversedDepth),this.projectionMatrixInverse.copy(this.projectionMatrix).invert()}toJSON(e){const n=super.toJSON(e);return n.object.zoom=this.zoom,n.object.left=this.left,n.object.right=this.right,n.object.top=this.top,n.object.bottom=this.bottom,n.object.near=this.near,n.object.far=this.far,this.view!==null&&(n.object.view=Object.assign({},this.view)),n}}class ey extends QM{constructor(){super(new qu(-5,5,5,-5,.5,500)),this.isDirectionalLightShadow=!0}}class ty extends km{constructor(e,n){super(e,n),this.isDirectionalLight=!0,this.type="DirectionalLight",this.position.copy(cn.DEFAULT_UP),this.updateMatrix(),this.target=new cn,this.shadow=new ey}dispose(){super.dispose(),this.shadow.dispose()}copy(e){return super.copy(e),this.target=e.target.clone(),this.shadow=e.shadow.clone(),this}toJSON(e){const n=super.toJSON(e);return n.object.shadow=this.shadow.toJSON(),n.object.target=this.target.uuid,n}}class ny extends km{constructor(e,n){super(e,n),this.isAmbientLight=!0,this.type="AmbientLight"}}const Zs=-90,Js=1;class iy extends cn{constructor(e,n,i){super(),this.type="CubeCamera",this.renderTarget=i,this.coordinateSystem=null,this.activeMipmapLevel=0;const s=new Dn(Zs,Js,e,n);s.layers=this.layers,this.add(s);const r=new Dn(Zs,Js,e,n);r.layers=this.layers,this.add(r);const o=new Dn(Zs,Js,e,n);o.layers=this.layers,this.add(o);const a=new Dn(Zs,Js,e,n);a.layers=this.layers,this.add(a);const l=new Dn(Zs,Js,e,n);l.layers=this.layers,this.add(l);const c=new Dn(Zs,Js,e,n);c.layers=this.layers,this.add(c)}updateCoordinateSystem(){const e=this.coordinateSystem,n=this.children.concat(),[i,s,r,o,a,l]=n;for(const c of n)this.remove(c);if(e===oi)i.up.set(0,1,0),i.lookAt(1,0,0),s.up.set(0,1,0),s.lookAt(-1,0,0),r.up.set(0,0,-1),r.lookAt(0,1,0),o.up.set(0,0,1),o.lookAt(0,-1,0),a.up.set(0,1,0),a.lookAt(0,0,1),l.up.set(0,1,0),l.lookAt(0,0,-1);else if(e===go)i.up.set(0,-1,0),i.lookAt(-1,0,0),s.up.set(0,-1,0),s.lookAt(1,0,0),r.up.set(0,0,1),r.lookAt(0,1,0),o.up.set(0,0,-1),o.lookAt(0,-1,0),a.up.set(0,-1,0),a.lookAt(0,0,1),l.up.set(0,-1,0),l.lookAt(0,0,-1);else throw new Error("THREE.CubeCamera.updateCoordinateSystem(): Invalid coordinate system: "+e);for(const c of n)this.add(c),c.updateMatrixWorld()}update(e,n){this.parent===null&&this.updateMatrixWorld();const{renderTarget:i,activeMipmapLevel:s}=this;this.coordinateSystem!==e.coordinateSystem&&(this.coordinateSystem=e.coordinateSystem,this.updateCoordinateSystem());const[r,o,a,l,c,u]=this.children,f=e.getRenderTarget(),d=e.getActiveCubeFace(),p=e.getActiveMipmapLevel(),g=e.xr.enabled;e.xr.enabled=!1;const M=i.texture.generateMipmaps;i.texture.generateMipmaps=!1;let _=!1;e.isWebGLRenderer===!0?_=e.state.buffers.depth.getReversed():_=e.reversedDepthBuffer,e.setRenderTarget(i,0,s),_&&e.autoClear===!1&&e.clearDepth(),e.render(n,r),e.setRenderTarget(i,1,s),_&&e.autoClear===!1&&e.clearDepth(),e.render(n,o),e.setRenderTarget(i,2,s),_&&e.autoClear===!1&&e.clearDepth(),e.render(n,a),e.setRenderTarget(i,3,s),_&&e.autoClear===!1&&e.clearDepth(),e.render(n,l),e.setRenderTarget(i,4,s),_&&e.autoClear===!1&&e.clearDepth(),e.render(n,c),i.texture.generateMipmaps=M,e.setRenderTarget(i,5,s),_&&e.autoClear===!1&&e.clearDepth(),e.render(n,u),e.setRenderTarget(f,d,p),e.xr.enabled=g,i.texture.needsPMREMUpdate=!0}}class sy extends Dn{constructor(e=[]){super(),this.isArrayCamera=!0,this.isMultiViewCamera=!1,this.cameras=e}}const Qu=class Qu{constructor(e,n,i,s){this.elements=[1,0,0,1],e!==void 0&&this.set(e,n,i,s)}identity(){return this.set(1,0,0,1),this}fromArray(e,n=0){for(let i=0;i<4;i++)this.elements[i]=e[i+n];return this}set(e,n,i,s){const r=this.elements;return r[0]=e,r[2]=n,r[1]=i,r[3]=s,this}};Qu.prototype.isMatrix2=!0;let jf=Qu;function Kf(t,e,n,i){const s=ry(i);switch(n){case wm:return t*e;case Rm:return t*e/s.components*s.byteLength;case Bu:return t*e/s.components*s.byteLength;case Ds:return t*e*2/s.components*s.byteLength;case ku:return t*e*2/s.components*s.byteLength;case Cm:return t*e*3/s.components*s.byteLength;case Bn:return t*e*4/s.components*s.byteLength;case Vu:return t*e*4/s.components*s.byteLength;case ra:case oa:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*8;case aa:case la:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*16;case Ic:case Dc:return Math.max(t,16)*Math.max(e,8)/4;case Pc:case Lc:return Math.max(t,8)*Math.max(e,8)/2;case Nc:case Uc:case Oc:case Bc:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*8;case Fc:case Sa:case kc:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*16;case Vc:return Math.floor((t+3)/4)*Math.floor((e+3)/4)*16;case zc:return Math.floor((t+4)/5)*Math.floor((e+3)/4)*16;case Gc:return Math.floor((t+4)/5)*Math.floor((e+4)/5)*16;case Hc:return Math.floor((t+5)/6)*Math.floor((e+4)/5)*16;case Wc:return Math.floor((t+5)/6)*Math.floor((e+5)/6)*16;case $c:return Math.floor((t+7)/8)*Math.floor((e+4)/5)*16;case Xc:return Math.floor((t+7)/8)*Math.floor((e+5)/6)*16;case qc:return Math.floor((t+7)/8)*Math.floor((e+7)/8)*16;case Yc:return Math.floor((t+9)/10)*Math.floor((e+4)/5)*16;case jc:return Math.floor((t+9)/10)*Math.floor((e+5)/6)*16;case Kc:return Math.floor((t+9)/10)*Math.floor((e+7)/8)*16;case Zc:return Math.floor((t+9)/10)*Math.floor((e+9)/10)*16;case Jc:return Math.floor((t+11)/12)*Math.floor((e+9)/10)*16;case Qc:return Math.floor((t+11)/12)*Math.floor((e+11)/12)*16;case eu:case tu:case nu:return Math.ceil(t/4)*Math.ceil(e/4)*16;case iu:case su:return Math.ceil(t/4)*Math.ceil(e/4)*8;case Ma:case ru:return Math.ceil(t/4)*Math.ceil(e/4)*16}throw new Error(`Unable to determine texture byte length for ${n} format.`)}function ry(t){switch(t){case Tn:case bm:return{byteLength:1,components:1};case po:case Em:case Fi:return{byteLength:2,components:1};case Fu:case Ou:return{byteLength:2,components:4};case di:case Uu:case ri:return{byteLength:4,components:1};case Tm:case Am:return{byteLength:4,components:3}}throw new Error(`Unknown texture type ${t}.`)}typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("register",{detail:{revision:Du}}));typeof window<"u"&&(window.__THREE__?tt("WARNING: Multiple instances of Three.js being imported."):window.__THREE__=Du);/**
 * @license
 * Copyright 2010-2026 Three.js Authors
 * SPDX-License-Identifier: MIT
 */function zm(){let t=null,e=!1,n=null,i=null;function s(r,o){n(r,o),i=t.requestAnimationFrame(s)}return{start:function(){e!==!0&&n!==null&&t!==null&&(i=t.requestAnimationFrame(s),e=!0)},stop:function(){t!==null&&t.cancelAnimationFrame(i),e=!1},setAnimationLoop:function(r){n=r},setContext:function(r){t=r}}}function oy(t){const e=new WeakMap;function n(a,l){const c=a.array,u=a.usage,f=c.byteLength,d=t.createBuffer();t.bindBuffer(l,d),t.bufferData(l,c,u),a.onUploadCallback();let p;if(c instanceof Float32Array)p=t.FLOAT;else if(typeof Float16Array<"u"&&c instanceof Float16Array)p=t.HALF_FLOAT;else if(c instanceof Uint16Array)a.isFloat16BufferAttribute?p=t.HALF_FLOAT:p=t.UNSIGNED_SHORT;else if(c instanceof Int16Array)p=t.SHORT;else if(c instanceof Uint32Array)p=t.UNSIGNED_INT;else if(c instanceof Int32Array)p=t.INT;else if(c instanceof Int8Array)p=t.BYTE;else if(c instanceof Uint8Array)p=t.UNSIGNED_BYTE;else if(c instanceof Uint8ClampedArray)p=t.UNSIGNED_BYTE;else throw new Error("THREE.WebGLAttributes: Unsupported buffer data format: "+c);return{buffer:d,type:p,bytesPerElement:c.BYTES_PER_ELEMENT,version:a.version,size:f}}function i(a,l,c){const u=l.array,f=l.updateRanges;if(t.bindBuffer(c,a),f.length===0)t.bufferSubData(c,0,u);else{f.sort((p,g)=>p.start-g.start);let d=0;for(let p=1;p<f.length;p++){const g=f[d],M=f[p];M.start<=g.start+g.count+1?g.count=Math.max(g.count,M.start+M.count-g.start):(++d,f[d]=M)}f.length=d+1;for(let p=0,g=f.length;p<g;p++){const M=f[p];t.bufferSubData(c,M.start*u.BYTES_PER_ELEMENT,u,M.start,M.count)}l.clearUpdateRanges()}l.onUploadCallback()}function s(a){return a.isInterleavedBufferAttribute&&(a=a.data),e.get(a)}function r(a){a.isInterleavedBufferAttribute&&(a=a.data);const l=e.get(a);l&&(t.deleteBuffer(l.buffer),e.delete(a))}function o(a,l){if(a.isInterleavedBufferAttribute&&(a=a.data),a.isGLBufferAttribute){const u=e.get(a);(!u||u.version<a.version)&&e.set(a,{buffer:a.buffer,type:a.type,bytesPerElement:a.elementSize,version:a.version});return}const c=e.get(a);if(c===void 0)e.set(a,n(a,l));else if(c.version<a.version){if(c.size!==a.array.byteLength)throw new Error("THREE.WebGLAttributes: The size of the buffer attribute's array buffer does not match the original size. Resizing buffer attributes is not supported.");i(c.buffer,a,l),c.version=a.version}}return{get:s,remove:r,update:o}}var ay=`#ifdef USE_ALPHAHASH
	if ( diffuseColor.a < getAlphaHashThreshold( vPosition ) ) discard;
#endif`,ly=`#ifdef USE_ALPHAHASH
	const float ALPHA_HASH_SCALE = 0.05;
	float hash2D( vec2 value ) {
		return fract( 1.0e4 * sin( 17.0 * value.x + 0.1 * value.y ) * ( 0.1 + abs( sin( 13.0 * value.y + value.x ) ) ) );
	}
	float hash3D( vec3 value ) {
		return hash2D( vec2( hash2D( value.xy ), value.z ) );
	}
	float getAlphaHashThreshold( vec3 position ) {
		float maxDeriv = max(
			length( dFdx( position.xyz ) ),
			length( dFdy( position.xyz ) )
		);
		float pixScale = 1.0 / ( ALPHA_HASH_SCALE * maxDeriv );
		vec2 pixScales = vec2(
			exp2( floor( log2( pixScale ) ) ),
			exp2( ceil( log2( pixScale ) ) )
		);
		vec2 alpha = vec2(
			hash3D( floor( pixScales.x * position.xyz ) ),
			hash3D( floor( pixScales.y * position.xyz ) )
		);
		float lerpFactor = fract( log2( pixScale ) );
		float x = ( 1.0 - lerpFactor ) * alpha.x + lerpFactor * alpha.y;
		float a = min( lerpFactor, 1.0 - lerpFactor );
		vec3 cases = vec3(
			x * x / ( 2.0 * a * ( 1.0 - a ) ),
			( x - 0.5 * a ) / ( 1.0 - a ),
			1.0 - ( ( 1.0 - x ) * ( 1.0 - x ) / ( 2.0 * a * ( 1.0 - a ) ) )
		);
		float threshold = ( x < ( 1.0 - a ) )
			? ( ( x < a ) ? cases.x : cases.y )
			: cases.z;
		return clamp( threshold , 1.0e-6, 1.0 );
	}
#endif`,cy=`#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, vAlphaMapUv ).g;
#endif`,uy=`#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,dy=`#ifdef USE_ALPHATEST
	#ifdef ALPHA_TO_COVERAGE
	diffuseColor.a = smoothstep( alphaTest, alphaTest + fwidth( diffuseColor.a ), diffuseColor.a );
	if ( diffuseColor.a == 0.0 ) discard;
	#else
	if ( diffuseColor.a < alphaTest ) discard;
	#endif
#endif`,fy=`#ifdef USE_ALPHATEST
	uniform float alphaTest;
#endif`,hy=`#ifdef USE_AOMAP
	float ambientOcclusion = ( texture2D( aoMap, vAoMapUv ).r - 1.0 ) * aoMapIntensity + 1.0;
	reflectedLight.indirectDiffuse *= ambientOcclusion;
	#if defined( USE_CLEARCOAT ) 
		clearcoatSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_SHEEN ) 
		sheenSpecularIndirect *= ambientOcclusion;
	#endif
	#if defined( USE_ENVMAP ) && defined( STANDARD )
		float dotNV = saturate( dot( geometryNormal, geometryViewDir ) );
		reflectedLight.indirectSpecular *= computeSpecularOcclusion( dotNV, ambientOcclusion, material.roughness );
	#endif
#endif`,py=`#ifdef USE_AOMAP
	uniform sampler2D aoMap;
	uniform float aoMapIntensity;
#endif`,my=`#ifdef USE_BATCHING
	#if ! defined( GL_ANGLE_multi_draw )
	#define gl_DrawID _gl_DrawID
	uniform int _gl_DrawID;
	#endif
	uniform highp sampler2D batchingTexture;
	uniform highp usampler2D batchingIdTexture;
	mat4 getBatchingMatrix( const in float i ) {
		int size = textureSize( batchingTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( batchingTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( batchingTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( batchingTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( batchingTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
	float getIndirectIndex( const in int i ) {
		int size = textureSize( batchingIdTexture, 0 ).x;
		int x = i % size;
		int y = i / size;
		return float( texelFetch( batchingIdTexture, ivec2( x, y ), 0 ).r );
	}
#endif
#ifdef USE_BATCHING_COLOR
	uniform sampler2D batchingColorTexture;
	vec4 getBatchingColor( const in float i ) {
		int size = textureSize( batchingColorTexture, 0 ).x;
		int j = int( i );
		int x = j % size;
		int y = j / size;
		return texelFetch( batchingColorTexture, ivec2( x, y ), 0 );
	}
#endif`,gy=`#ifdef USE_BATCHING
	mat4 batchingMatrix = getBatchingMatrix( getIndirectIndex( gl_DrawID ) );
#endif`,_y=`vec3 transformed = vec3( position );
#ifdef USE_ALPHAHASH
	vPosition = vec3( position );
#endif`,vy=`vec3 objectNormal = vec3( normal );
#ifdef USE_TANGENT
	vec3 objectTangent = vec3( tangent.xyz );
#endif`,xy=`float G_BlinnPhong_Implicit( ) {
	return 0.25;
}
float D_BlinnPhong( const in float shininess, const in float dotNH ) {
	return RECIPROCAL_PI * ( shininess * 0.5 + 1.0 ) * pow( dotNH, shininess );
}
vec3 BRDF_BlinnPhong( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in vec3 specularColor, const in float shininess ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( specularColor, 1.0, dotVH );
	float G = G_BlinnPhong_Implicit( );
	float D = D_BlinnPhong( shininess, dotNH );
	return F * ( G * D );
} // validated`,Sy=`#ifdef USE_IRIDESCENCE
	const mat3 XYZ_TO_REC709 = mat3(
		 3.2404542, -0.9692660,  0.0556434,
		-1.5371385,  1.8760108, -0.2040259,
		-0.4985314,  0.0415560,  1.0572252
	);
	vec3 Fresnel0ToIor( vec3 fresnel0 ) {
		vec3 sqrtF0 = sqrt( fresnel0 );
		return ( vec3( 1.0 ) + sqrtF0 ) / ( vec3( 1.0 ) - sqrtF0 );
	}
	vec3 IorToFresnel0( vec3 transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - vec3( incidentIor ) ) / ( transmittedIor + vec3( incidentIor ) ) );
	}
	float IorToFresnel0( float transmittedIor, float incidentIor ) {
		return pow2( ( transmittedIor - incidentIor ) / ( transmittedIor + incidentIor ));
	}
	vec3 evalSensitivity( float OPD, vec3 shift ) {
		float phase = 2.0 * PI * OPD * 1.0e-9;
		vec3 val = vec3( 5.4856e-13, 4.4201e-13, 5.2481e-13 );
		vec3 pos = vec3( 1.6810e+06, 1.7953e+06, 2.2084e+06 );
		vec3 var = vec3( 4.3278e+09, 9.3046e+09, 6.6121e+09 );
		vec3 xyz = val * sqrt( 2.0 * PI * var ) * cos( pos * phase + shift ) * exp( - pow2( phase ) * var );
		xyz.x += 9.7470e-14 * sqrt( 2.0 * PI * 4.5282e+09 ) * cos( 2.2399e+06 * phase + shift[ 0 ] ) * exp( - 4.5282e+09 * pow2( phase ) );
		xyz /= 1.0685e-7;
		vec3 rgb = XYZ_TO_REC709 * xyz;
		return rgb;
	}
	vec3 evalIridescence( float outsideIOR, float eta2, float cosTheta1, float thinFilmThickness, vec3 baseF0 ) {
		vec3 I;
		float iridescenceIOR = mix( outsideIOR, eta2, smoothstep( 0.0, 0.03, thinFilmThickness ) );
		float sinTheta2Sq = pow2( outsideIOR / iridescenceIOR ) * ( 1.0 - pow2( cosTheta1 ) );
		float cosTheta2Sq = 1.0 - sinTheta2Sq;
		if ( cosTheta2Sq < 0.0 ) {
			return vec3( 1.0 );
		}
		float cosTheta2 = sqrt( cosTheta2Sq );
		float R0 = IorToFresnel0( iridescenceIOR, outsideIOR );
		float R12 = F_Schlick( R0, 1.0, cosTheta1 );
		float T121 = 1.0 - R12;
		float phi12 = 0.0;
		if ( iridescenceIOR < outsideIOR ) phi12 = PI;
		float phi21 = PI - phi12;
		vec3 baseIOR = Fresnel0ToIor( clamp( baseF0, 0.0, 0.9999 ) );		vec3 R1 = IorToFresnel0( baseIOR, iridescenceIOR );
		vec3 R23 = F_Schlick( R1, 1.0, cosTheta2 );
		vec3 phi23 = vec3( 0.0 );
		if ( baseIOR[ 0 ] < iridescenceIOR ) phi23[ 0 ] = PI;
		if ( baseIOR[ 1 ] < iridescenceIOR ) phi23[ 1 ] = PI;
		if ( baseIOR[ 2 ] < iridescenceIOR ) phi23[ 2 ] = PI;
		float OPD = 2.0 * iridescenceIOR * thinFilmThickness * cosTheta2;
		vec3 phi = vec3( phi21 ) + phi23;
		vec3 R123 = clamp( R12 * R23, 1e-5, 0.9999 );
		vec3 r123 = sqrt( R123 );
		vec3 Rs = pow2( T121 ) * R23 / ( vec3( 1.0 ) - R123 );
		vec3 C0 = R12 + Rs;
		I = C0;
		vec3 Cm = Rs - T121;
		for ( int m = 1; m <= 2; ++ m ) {
			Cm *= r123;
			vec3 Sm = 2.0 * evalSensitivity( float( m ) * OPD, float( m ) * phi );
			I += Cm * Sm;
		}
		return max( I, vec3( 0.0 ) );
	}
#endif`,My=`#ifdef USE_BUMPMAP
	uniform sampler2D bumpMap;
	uniform float bumpScale;
	vec2 dHdxy_fwd() {
		vec2 dSTdx = dFdx( vBumpMapUv );
		vec2 dSTdy = dFdy( vBumpMapUv );
		float Hll = bumpScale * texture2D( bumpMap, vBumpMapUv ).x;
		float dBx = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdx ).x - Hll;
		float dBy = bumpScale * texture2D( bumpMap, vBumpMapUv + dSTdy ).x - Hll;
		return vec2( dBx, dBy );
	}
	vec3 perturbNormalArb( vec3 surf_pos, vec3 surf_norm, vec2 dHdxy, float faceDirection ) {
		vec3 vSigmaX = normalize( dFdx( surf_pos.xyz ) );
		vec3 vSigmaY = normalize( dFdy( surf_pos.xyz ) );
		vec3 vN = surf_norm;
		vec3 R1 = cross( vSigmaY, vN );
		vec3 R2 = cross( vN, vSigmaX );
		float fDet = dot( vSigmaX, R1 ) * faceDirection;
		vec3 vGrad = sign( fDet ) * ( dHdxy.x * R1 + dHdxy.y * R2 );
		return normalize( abs( fDet ) * surf_norm - vGrad );
	}
#endif`,yy=`#if NUM_CLIPPING_PLANES > 0
	vec4 plane;
	#ifdef ALPHA_TO_COVERAGE
		float distanceToPlane, distanceGradient;
		float clipOpacity = 1.0;
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
			distanceGradient = fwidth( distanceToPlane ) / 2.0;
			clipOpacity *= smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			if ( clipOpacity == 0.0 ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			float unionClipOpacity = 1.0;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				distanceToPlane = - dot( vClipPosition, plane.xyz ) + plane.w;
				distanceGradient = fwidth( distanceToPlane ) / 2.0;
				unionClipOpacity *= 1.0 - smoothstep( - distanceGradient, distanceGradient, distanceToPlane );
			}
			#pragma unroll_loop_end
			clipOpacity *= 1.0 - unionClipOpacity;
		#endif
		diffuseColor.a *= clipOpacity;
		if ( diffuseColor.a == 0.0 ) discard;
	#else
		#pragma unroll_loop_start
		for ( int i = 0; i < UNION_CLIPPING_PLANES; i ++ ) {
			plane = clippingPlanes[ i ];
			if ( dot( vClipPosition, plane.xyz ) > plane.w ) discard;
		}
		#pragma unroll_loop_end
		#if UNION_CLIPPING_PLANES < NUM_CLIPPING_PLANES
			bool clipped = true;
			#pragma unroll_loop_start
			for ( int i = UNION_CLIPPING_PLANES; i < NUM_CLIPPING_PLANES; i ++ ) {
				plane = clippingPlanes[ i ];
				clipped = ( dot( vClipPosition, plane.xyz ) > plane.w ) && clipped;
			}
			#pragma unroll_loop_end
			if ( clipped ) discard;
		#endif
	#endif
#endif`,by=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
	uniform vec4 clippingPlanes[ NUM_CLIPPING_PLANES ];
#endif`,Ey=`#if NUM_CLIPPING_PLANES > 0
	varying vec3 vClipPosition;
#endif`,Ty=`#if NUM_CLIPPING_PLANES > 0
	vClipPosition = - mvPosition.xyz;
#endif`,Ay=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	diffuseColor *= vColor;
#endif`,wy=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA )
	varying vec4 vColor;
#endif`,Cy=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	varying vec4 vColor;
#endif`,Ry=`#if defined( USE_COLOR ) || defined( USE_COLOR_ALPHA ) || defined( USE_INSTANCING_COLOR ) || defined( USE_BATCHING_COLOR )
	vColor = vec4( 1.0 );
#endif
#ifdef USE_COLOR_ALPHA
	vColor *= color;
#elif defined( USE_COLOR )
	vColor.rgb *= color;
#endif
#ifdef USE_INSTANCING_COLOR
	vColor.rgb *= instanceColor.rgb;
#endif
#ifdef USE_BATCHING_COLOR
	vColor *= getBatchingColor( getIndirectIndex( gl_DrawID ) );
#endif`,Py=`#define PI 3.141592653589793
#define PI2 6.283185307179586
#define PI_HALF 1.5707963267948966
#define RECIPROCAL_PI 0.3183098861837907
#define RECIPROCAL_PI2 0.15915494309189535
#define EPSILON 1e-6
#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
#define whiteComplement( a ) ( 1.0 - saturate( a ) )
float pow2( const in float x ) { return x*x; }
vec3 pow2( const in vec3 x ) { return x*x; }
float pow3( const in float x ) { return x*x*x; }
float pow4( const in float x ) { float x2 = x*x; return x2*x2; }
float max3( const in vec3 v ) { return max( max( v.x, v.y ), v.z ); }
float average( const in vec3 v ) { return dot( v, vec3( 0.3333333 ) ); }
highp float rand( const in vec2 uv ) {
	const highp float a = 12.9898, b = 78.233, c = 43758.5453;
	highp float dt = dot( uv.xy, vec2( a,b ) ), sn = mod( dt, PI );
	return fract( sin( sn ) * c );
}
#ifdef HIGH_PRECISION
	float precisionSafeLength( vec3 v ) { return length( v ); }
#else
	float precisionSafeLength( vec3 v ) {
		float maxComponent = max3( abs( v ) );
		return length( v / maxComponent ) * maxComponent;
	}
#endif
struct IncidentLight {
	vec3 color;
	vec3 direction;
	bool visible;
};
struct ReflectedLight {
	vec3 directDiffuse;
	vec3 directSpecular;
	vec3 indirectDiffuse;
	vec3 indirectSpecular;
};
#ifdef USE_ALPHAHASH
	varying vec3 vPosition;
#endif
vec3 transformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );
}
vec3 inverseTransformDirection( in vec3 dir, in mat4 matrix ) {
	return normalize( ( vec4( dir, 0.0 ) * matrix ).xyz );
}
bool isPerspectiveMatrix( mat4 m ) {
	return m[ 2 ][ 3 ] == - 1.0;
}
vec2 equirectUv( in vec3 dir ) {
	float u = atan( dir.z, dir.x ) * RECIPROCAL_PI2 + 0.5;
	float v = asin( clamp( dir.y, - 1.0, 1.0 ) ) * RECIPROCAL_PI + 0.5;
	return vec2( u, v );
}
vec3 BRDF_Lambert( const in vec3 diffuseColor ) {
	return RECIPROCAL_PI * diffuseColor;
}
vec3 F_Schlick( const in vec3 f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
}
float F_Schlick( const in float f0, const in float f90, const in float dotVH ) {
	float fresnel = exp2( ( - 5.55473 * dotVH - 6.98316 ) * dotVH );
	return f0 * ( 1.0 - fresnel ) + ( f90 * fresnel );
} // validated`,Iy=`#ifdef ENVMAP_TYPE_CUBE_UV
	#define cubeUV_minMipLevel 4.0
	#define cubeUV_minTileSize 16.0
	float getFace( vec3 direction ) {
		vec3 absDirection = abs( direction );
		float face = - 1.0;
		if ( absDirection.x > absDirection.z ) {
			if ( absDirection.x > absDirection.y )
				face = direction.x > 0.0 ? 0.0 : 3.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		} else {
			if ( absDirection.z > absDirection.y )
				face = direction.z > 0.0 ? 2.0 : 5.0;
			else
				face = direction.y > 0.0 ? 1.0 : 4.0;
		}
		return face;
	}
	vec2 getUV( vec3 direction, float face ) {
		vec2 uv;
		if ( face == 0.0 ) {
			uv = vec2( direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 1.0 ) {
			uv = vec2( - direction.x, - direction.z ) / abs( direction.y );
		} else if ( face == 2.0 ) {
			uv = vec2( - direction.x, direction.y ) / abs( direction.z );
		} else if ( face == 3.0 ) {
			uv = vec2( - direction.z, direction.y ) / abs( direction.x );
		} else if ( face == 4.0 ) {
			uv = vec2( - direction.x, direction.z ) / abs( direction.y );
		} else {
			uv = vec2( direction.x, direction.y ) / abs( direction.z );
		}
		return 0.5 * ( uv + 1.0 );
	}
	vec3 bilinearCubeUV( sampler2D envMap, vec3 direction, float mipInt ) {
		float face = getFace( direction );
		float filterInt = max( cubeUV_minMipLevel - mipInt, 0.0 );
		mipInt = max( mipInt, cubeUV_minMipLevel );
		float faceSize = exp2( mipInt );
		highp vec2 uv = getUV( direction, face ) * ( faceSize - 2.0 ) + 1.0;
		if ( face > 2.0 ) {
			uv.y += faceSize;
			face -= 3.0;
		}
		uv.x += face * faceSize;
		uv.x += filterInt * 3.0 * cubeUV_minTileSize;
		uv.y += 4.0 * ( exp2( CUBEUV_MAX_MIP ) - faceSize );
		uv.x *= CUBEUV_TEXEL_WIDTH;
		uv.y *= CUBEUV_TEXEL_HEIGHT;
		#ifdef texture2DGradEXT
			return texture2DGradEXT( envMap, uv, vec2( 0.0 ), vec2( 0.0 ) ).rgb;
		#else
			return texture2D( envMap, uv ).rgb;
		#endif
	}
	#define cubeUV_r0 1.0
	#define cubeUV_m0 - 2.0
	#define cubeUV_r1 0.8
	#define cubeUV_m1 - 1.0
	#define cubeUV_r4 0.4
	#define cubeUV_m4 2.0
	#define cubeUV_r5 0.305
	#define cubeUV_m5 3.0
	#define cubeUV_r6 0.21
	#define cubeUV_m6 4.0
	float roughnessToMip( float roughness ) {
		float mip = 0.0;
		if ( roughness >= cubeUV_r1 ) {
			mip = ( cubeUV_r0 - roughness ) * ( cubeUV_m1 - cubeUV_m0 ) / ( cubeUV_r0 - cubeUV_r1 ) + cubeUV_m0;
		} else if ( roughness >= cubeUV_r4 ) {
			mip = ( cubeUV_r1 - roughness ) * ( cubeUV_m4 - cubeUV_m1 ) / ( cubeUV_r1 - cubeUV_r4 ) + cubeUV_m1;
		} else if ( roughness >= cubeUV_r5 ) {
			mip = ( cubeUV_r4 - roughness ) * ( cubeUV_m5 - cubeUV_m4 ) / ( cubeUV_r4 - cubeUV_r5 ) + cubeUV_m4;
		} else if ( roughness >= cubeUV_r6 ) {
			mip = ( cubeUV_r5 - roughness ) * ( cubeUV_m6 - cubeUV_m5 ) / ( cubeUV_r5 - cubeUV_r6 ) + cubeUV_m5;
		} else {
			mip = - 2.0 * log2( 1.16 * roughness );		}
		return mip;
	}
	vec4 textureCubeUV( sampler2D envMap, vec3 sampleDir, float roughness ) {
		float mip = clamp( roughnessToMip( roughness ), cubeUV_m0, CUBEUV_MAX_MIP );
		float mipF = fract( mip );
		float mipInt = floor( mip );
		vec3 color0 = bilinearCubeUV( envMap, sampleDir, mipInt );
		if ( mipF == 0.0 ) {
			return vec4( color0, 1.0 );
		} else {
			vec3 color1 = bilinearCubeUV( envMap, sampleDir, mipInt + 1.0 );
			return vec4( mix( color0, color1, mipF ), 1.0 );
		}
	}
#endif`,Ly=`vec3 transformedNormal = objectNormal;
#ifdef USE_TANGENT
	vec3 transformedTangent = objectTangent;
#endif
#ifdef USE_BATCHING
	mat3 bm = mat3( batchingMatrix );
	transformedNormal /= vec3( dot( bm[ 0 ], bm[ 0 ] ), dot( bm[ 1 ], bm[ 1 ] ), dot( bm[ 2 ], bm[ 2 ] ) );
	transformedNormal = bm * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = bm * transformedTangent;
	#endif
#endif
#ifdef USE_INSTANCING
	mat3 im = mat3( instanceMatrix );
	transformedNormal /= vec3( dot( im[ 0 ], im[ 0 ] ), dot( im[ 1 ], im[ 1 ] ), dot( im[ 2 ], im[ 2 ] ) );
	transformedNormal = im * transformedNormal;
	#ifdef USE_TANGENT
		transformedTangent = im * transformedTangent;
	#endif
#endif
transformedNormal = normalMatrix * transformedNormal;
#ifdef FLIP_SIDED
	transformedNormal = - transformedNormal;
#endif
#ifdef USE_TANGENT
	transformedTangent = ( modelViewMatrix * vec4( transformedTangent, 0.0 ) ).xyz;
	#ifdef FLIP_SIDED
		transformedTangent = - transformedTangent;
	#endif
#endif`,Dy=`#ifdef USE_DISPLACEMENTMAP
	uniform sampler2D displacementMap;
	uniform float displacementScale;
	uniform float displacementBias;
#endif`,Ny=`#ifdef USE_DISPLACEMENTMAP
	transformed += normalize( objectNormal ) * ( texture2D( displacementMap, vDisplacementMapUv ).x * displacementScale + displacementBias );
#endif`,Uy=`#ifdef USE_EMISSIVEMAP
	vec4 emissiveColor = texture2D( emissiveMap, vEmissiveMapUv );
	#ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
		emissiveColor = sRGBTransferEOTF( emissiveColor );
	#endif
	totalEmissiveRadiance *= emissiveColor.rgb;
#endif`,Fy=`#ifdef USE_EMISSIVEMAP
	uniform sampler2D emissiveMap;
#endif`,Oy="gl_FragColor = linearToOutputTexel( gl_FragColor );",By=`vec4 LinearTransferOETF( in vec4 value ) {
	return value;
}
vec4 sRGBTransferEOTF( in vec4 value ) {
	return vec4( mix( pow( value.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), value.rgb * 0.0773993808, vec3( lessThanEqual( value.rgb, vec3( 0.04045 ) ) ) ), value.a );
}
vec4 sRGBTransferOETF( in vec4 value ) {
	return vec4( mix( pow( value.rgb, vec3( 0.41666 ) ) * 1.055 - vec3( 0.055 ), value.rgb * 12.92, vec3( lessThanEqual( value.rgb, vec3( 0.0031308 ) ) ) ), value.a );
}`,ky=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vec3 cameraToFrag;
		if ( isOrthographic ) {
			cameraToFrag = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToFrag = normalize( vWorldPosition - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vec3 reflectVec = reflect( cameraToFrag, worldNormal );
		#else
			vec3 reflectVec = refract( cameraToFrag, worldNormal, refractionRatio );
		#endif
	#else
		vec3 reflectVec = vReflect;
	#endif
	#ifdef ENVMAP_TYPE_CUBE
		vec4 envColor = textureCube( envMap, envMapRotation * reflectVec );
		#ifdef ENVMAP_BLENDING_MULTIPLY
			outgoingLight = mix( outgoingLight, outgoingLight * envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_MIX )
			outgoingLight = mix( outgoingLight, envColor.xyz, specularStrength * reflectivity );
		#elif defined( ENVMAP_BLENDING_ADD )
			outgoingLight += envColor.xyz * specularStrength * reflectivity;
		#endif
	#endif
#endif`,Vy=`#ifdef USE_ENVMAP
	uniform float envMapIntensity;
	uniform mat3 envMapRotation;
	#ifdef ENVMAP_TYPE_CUBE
		uniform samplerCube envMap;
	#else
		uniform sampler2D envMap;
	#endif
#endif`,zy=`#ifdef USE_ENVMAP
	uniform float reflectivity;
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		varying vec3 vWorldPosition;
		uniform float refractionRatio;
	#else
		varying vec3 vReflect;
	#endif
#endif`,Gy=`#ifdef USE_ENVMAP
	#if defined( USE_BUMPMAP ) || defined( USE_NORMALMAP ) || defined( PHONG ) || defined( LAMBERT )
		#define ENV_WORLDPOS
	#endif
	#ifdef ENV_WORLDPOS
		
		varying vec3 vWorldPosition;
	#else
		varying vec3 vReflect;
		uniform float refractionRatio;
	#endif
#endif`,Hy=`#ifdef USE_ENVMAP
	#ifdef ENV_WORLDPOS
		vWorldPosition = worldPosition.xyz;
	#else
		vec3 cameraToVertex;
		if ( isOrthographic ) {
			cameraToVertex = normalize( vec3( - viewMatrix[ 0 ][ 2 ], - viewMatrix[ 1 ][ 2 ], - viewMatrix[ 2 ][ 2 ] ) );
		} else {
			cameraToVertex = normalize( worldPosition.xyz - cameraPosition );
		}
		vec3 worldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
		#ifdef ENVMAP_MODE_REFLECTION
			vReflect = reflect( cameraToVertex, worldNormal );
		#else
			vReflect = refract( cameraToVertex, worldNormal, refractionRatio );
		#endif
	#endif
#endif`,Wy=`#ifdef USE_FOG
	vFogDepth = - mvPosition.z;
#endif`,$y=`#ifdef USE_FOG
	varying float vFogDepth;
#endif`,Xy=`#ifdef USE_FOG
	#ifdef FOG_EXP2
		float fogFactor = 1.0 - exp( - fogDensity * fogDensity * vFogDepth * vFogDepth );
	#else
		float fogFactor = smoothstep( fogNear, fogFar, vFogDepth );
	#endif
	gl_FragColor.rgb = mix( gl_FragColor.rgb, fogColor, fogFactor );
#endif`,qy=`#ifdef USE_FOG
	uniform vec3 fogColor;
	varying float vFogDepth;
	#ifdef FOG_EXP2
		uniform float fogDensity;
	#else
		uniform float fogNear;
		uniform float fogFar;
	#endif
#endif`,Yy=`#ifdef USE_GRADIENTMAP
	uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
	float dotNL = dot( normal, lightDirection );
	vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
	#ifdef USE_GRADIENTMAP
		return vec3( texture2D( gradientMap, coord ).r );
	#else
		vec2 fw = fwidth( coord ) * 0.5;
		return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
	#endif
}`,jy=`#ifdef USE_LIGHTMAP
	uniform sampler2D lightMap;
	uniform float lightMapIntensity;
#endif`,Ky=`LambertMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularStrength = specularStrength;`,Zy=`varying vec3 vViewPosition;
struct LambertMaterial {
	vec3 diffuseColor;
	float specularStrength;
};
void RE_Direct_Lambert( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Lambert( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Lambert
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Lambert`,Jy=`uniform bool receiveShadow;
uniform vec3 ambientLightColor;
#if defined( USE_LIGHT_PROBES )
	uniform vec3 lightProbe[ 9 ];
#endif
vec3 shGetIrradianceAt( in vec3 normal, in vec3 shCoefficients[ 9 ] ) {
	float x = normal.x, y = normal.y, z = normal.z;
	vec3 result = shCoefficients[ 0 ] * 0.886227;
	result += shCoefficients[ 1 ] * 2.0 * 0.511664 * y;
	result += shCoefficients[ 2 ] * 2.0 * 0.511664 * z;
	result += shCoefficients[ 3 ] * 2.0 * 0.511664 * x;
	result += shCoefficients[ 4 ] * 2.0 * 0.429043 * x * y;
	result += shCoefficients[ 5 ] * 2.0 * 0.429043 * y * z;
	result += shCoefficients[ 6 ] * ( 0.743125 * z * z - 0.247708 );
	result += shCoefficients[ 7 ] * 2.0 * 0.429043 * x * z;
	result += shCoefficients[ 8 ] * 0.429043 * ( x * x - y * y );
	return result;
}
vec3 getLightProbeIrradiance( const in vec3 lightProbe[ 9 ], const in vec3 normal ) {
	vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
	vec3 irradiance = shGetIrradianceAt( worldNormal, lightProbe );
	return irradiance;
}
vec3 getAmbientLightIrradiance( const in vec3 ambientLightColor ) {
	vec3 irradiance = ambientLightColor;
	return irradiance;
}
float getDistanceAttenuation( const in float lightDistance, const in float cutoffDistance, const in float decayExponent ) {
	float distanceFalloff = 1.0 / max( pow( lightDistance, decayExponent ), 0.01 );
	if ( cutoffDistance > 0.0 ) {
		distanceFalloff *= pow2( saturate( 1.0 - pow4( lightDistance / cutoffDistance ) ) );
	}
	return distanceFalloff;
}
float getSpotAttenuation( const in float coneCosine, const in float penumbraCosine, const in float angleCosine ) {
	return smoothstep( coneCosine, penumbraCosine, angleCosine );
}
#if NUM_DIR_LIGHTS > 0
	struct DirectionalLight {
		vec3 direction;
		vec3 color;
	};
	uniform DirectionalLight directionalLights[ NUM_DIR_LIGHTS ];
	void getDirectionalLightInfo( const in DirectionalLight directionalLight, out IncidentLight light ) {
		light.color = directionalLight.color;
		light.direction = directionalLight.direction;
		light.visible = true;
	}
#endif
#if NUM_POINT_LIGHTS > 0
	struct PointLight {
		vec3 position;
		vec3 color;
		float distance;
		float decay;
	};
	uniform PointLight pointLights[ NUM_POINT_LIGHTS ];
	void getPointLightInfo( const in PointLight pointLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = pointLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float lightDistance = length( lVector );
		light.color = pointLight.color;
		light.color *= getDistanceAttenuation( lightDistance, pointLight.distance, pointLight.decay );
		light.visible = ( light.color != vec3( 0.0 ) );
	}
#endif
#if NUM_SPOT_LIGHTS > 0
	struct SpotLight {
		vec3 position;
		vec3 direction;
		vec3 color;
		float distance;
		float decay;
		float coneCos;
		float penumbraCos;
	};
	uniform SpotLight spotLights[ NUM_SPOT_LIGHTS ];
	void getSpotLightInfo( const in SpotLight spotLight, const in vec3 geometryPosition, out IncidentLight light ) {
		vec3 lVector = spotLight.position - geometryPosition;
		light.direction = normalize( lVector );
		float angleCos = dot( light.direction, spotLight.direction );
		float spotAttenuation = getSpotAttenuation( spotLight.coneCos, spotLight.penumbraCos, angleCos );
		if ( spotAttenuation > 0.0 ) {
			float lightDistance = length( lVector );
			light.color = spotLight.color * spotAttenuation;
			light.color *= getDistanceAttenuation( lightDistance, spotLight.distance, spotLight.decay );
			light.visible = ( light.color != vec3( 0.0 ) );
		} else {
			light.color = vec3( 0.0 );
			light.visible = false;
		}
	}
#endif
#if NUM_RECT_AREA_LIGHTS > 0
	struct RectAreaLight {
		vec3 color;
		vec3 position;
		vec3 halfWidth;
		vec3 halfHeight;
	};
	uniform sampler2D ltc_1;	uniform sampler2D ltc_2;
	uniform RectAreaLight rectAreaLights[ NUM_RECT_AREA_LIGHTS ];
#endif
#if NUM_HEMI_LIGHTS > 0
	struct HemisphereLight {
		vec3 direction;
		vec3 skyColor;
		vec3 groundColor;
	};
	uniform HemisphereLight hemisphereLights[ NUM_HEMI_LIGHTS ];
	vec3 getHemisphereLightIrradiance( const in HemisphereLight hemiLight, const in vec3 normal ) {
		float dotNL = dot( normal, hemiLight.direction );
		float hemiDiffuseWeight = 0.5 * dotNL + 0.5;
		vec3 irradiance = mix( hemiLight.groundColor, hemiLight.skyColor, hemiDiffuseWeight );
		return irradiance;
	}
#endif
#include <lightprobes_pars_fragment>`,Qy=`#ifdef USE_ENVMAP
	vec3 getIBLIrradiance( const in vec3 normal ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 worldNormal = inverseTransformDirection( normal, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * worldNormal, 1.0 );
			return PI * envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	vec3 getIBLRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness ) {
		#ifdef ENVMAP_TYPE_CUBE_UV
			vec3 reflectVec = reflect( - viewDir, normal );
			reflectVec = normalize( mix( reflectVec, normal, pow4( roughness ) ) );
			reflectVec = inverseTransformDirection( reflectVec, viewMatrix );
			vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );
			return envMapColor.rgb * envMapIntensity;
		#else
			return vec3( 0.0 );
		#endif
	}
	#ifdef USE_ANISOTROPY
		vec3 getIBLAnisotropyRadiance( const in vec3 viewDir, const in vec3 normal, const in float roughness, const in vec3 bitangent, const in float anisotropy ) {
			#ifdef ENVMAP_TYPE_CUBE_UV
				vec3 bentNormal = cross( bitangent, viewDir );
				bentNormal = normalize( cross( bentNormal, bitangent ) );
				bentNormal = normalize( mix( bentNormal, normal, pow2( pow2( 1.0 - anisotropy * ( 1.0 - roughness ) ) ) ) );
				return getIBLRadiance( viewDir, bentNormal, roughness );
			#else
				return vec3( 0.0 );
			#endif
		}
	#endif
#endif`,eb=`ToonMaterial material;
material.diffuseColor = diffuseColor.rgb;`,tb=`varying vec3 vViewPosition;
struct ToonMaterial {
	vec3 diffuseColor;
};
void RE_Direct_Toon( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 irradiance = getGradientIrradiance( geometryNormal, directLight.direction ) * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
void RE_IndirectDiffuse_Toon( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in ToonMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_Toon
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Toon`,nb=`BlinnPhongMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.specularColor = specular;
material.specularShininess = shininess;
material.specularStrength = specularStrength;`,ib=`varying vec3 vViewPosition;
struct BlinnPhongMaterial {
	vec3 diffuseColor;
	vec3 specularColor;
	float specularShininess;
	float specularStrength;
};
void RE_Direct_BlinnPhong( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
	reflectedLight.directSpecular += irradiance * BRDF_BlinnPhong( directLight.direction, geometryViewDir, geometryNormal, material.specularColor, material.specularShininess ) * material.specularStrength;
}
void RE_IndirectDiffuse_BlinnPhong( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in BlinnPhongMaterial material, inout ReflectedLight reflectedLight ) {
	reflectedLight.indirectDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );
}
#define RE_Direct				RE_Direct_BlinnPhong
#define RE_IndirectDiffuse		RE_IndirectDiffuse_BlinnPhong`,sb=`PhysicalMaterial material;
material.diffuseColor = diffuseColor.rgb;
material.diffuseContribution = diffuseColor.rgb * ( 1.0 - metalnessFactor );
material.metalness = metalnessFactor;
vec3 dxy = max( abs( dFdx( nonPerturbedNormal ) ), abs( dFdy( nonPerturbedNormal ) ) );
float geometryRoughness = max( max( dxy.x, dxy.y ), dxy.z );
material.roughness = max( roughnessFactor, 0.0525 );material.roughness += geometryRoughness;
material.roughness = min( material.roughness, 1.0 );
#ifdef IOR
	material.ior = ior;
	#ifdef USE_SPECULAR
		float specularIntensityFactor = specularIntensity;
		vec3 specularColorFactor = specularColor;
		#ifdef USE_SPECULAR_COLORMAP
			specularColorFactor *= texture2D( specularColorMap, vSpecularColorMapUv ).rgb;
		#endif
		#ifdef USE_SPECULAR_INTENSITYMAP
			specularIntensityFactor *= texture2D( specularIntensityMap, vSpecularIntensityMapUv ).a;
		#endif
		material.specularF90 = mix( specularIntensityFactor, 1.0, metalnessFactor );
	#else
		float specularIntensityFactor = 1.0;
		vec3 specularColorFactor = vec3( 1.0 );
		material.specularF90 = 1.0;
	#endif
	material.specularColor = min( pow2( ( material.ior - 1.0 ) / ( material.ior + 1.0 ) ) * specularColorFactor, vec3( 1.0 ) ) * specularIntensityFactor;
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
#else
	material.specularColor = vec3( 0.04 );
	material.specularColorBlended = mix( material.specularColor, diffuseColor.rgb, metalnessFactor );
	material.specularF90 = 1.0;
#endif
#ifdef USE_CLEARCOAT
	material.clearcoat = clearcoat;
	material.clearcoatRoughness = clearcoatRoughness;
	material.clearcoatF0 = vec3( 0.04 );
	material.clearcoatF90 = 1.0;
	#ifdef USE_CLEARCOATMAP
		material.clearcoat *= texture2D( clearcoatMap, vClearcoatMapUv ).x;
	#endif
	#ifdef USE_CLEARCOAT_ROUGHNESSMAP
		material.clearcoatRoughness *= texture2D( clearcoatRoughnessMap, vClearcoatRoughnessMapUv ).y;
	#endif
	material.clearcoat = saturate( material.clearcoat );	material.clearcoatRoughness = max( material.clearcoatRoughness, 0.0525 );
	material.clearcoatRoughness += geometryRoughness;
	material.clearcoatRoughness = min( material.clearcoatRoughness, 1.0 );
#endif
#ifdef USE_DISPERSION
	material.dispersion = dispersion;
#endif
#ifdef USE_IRIDESCENCE
	material.iridescence = iridescence;
	material.iridescenceIOR = iridescenceIOR;
	#ifdef USE_IRIDESCENCEMAP
		material.iridescence *= texture2D( iridescenceMap, vIridescenceMapUv ).r;
	#endif
	#ifdef USE_IRIDESCENCE_THICKNESSMAP
		material.iridescenceThickness = (iridescenceThicknessMaximum - iridescenceThicknessMinimum) * texture2D( iridescenceThicknessMap, vIridescenceThicknessMapUv ).g + iridescenceThicknessMinimum;
	#else
		material.iridescenceThickness = iridescenceThicknessMaximum;
	#endif
#endif
#ifdef USE_SHEEN
	material.sheenColor = sheenColor;
	#ifdef USE_SHEEN_COLORMAP
		material.sheenColor *= texture2D( sheenColorMap, vSheenColorMapUv ).rgb;
	#endif
	material.sheenRoughness = clamp( sheenRoughness, 0.0001, 1.0 );
	#ifdef USE_SHEEN_ROUGHNESSMAP
		material.sheenRoughness *= texture2D( sheenRoughnessMap, vSheenRoughnessMapUv ).a;
	#endif
#endif
#ifdef USE_ANISOTROPY
	#ifdef USE_ANISOTROPYMAP
		mat2 anisotropyMat = mat2( anisotropyVector.x, anisotropyVector.y, - anisotropyVector.y, anisotropyVector.x );
		vec3 anisotropyPolar = texture2D( anisotropyMap, vAnisotropyMapUv ).rgb;
		vec2 anisotropyV = anisotropyMat * normalize( 2.0 * anisotropyPolar.rg - vec2( 1.0 ) ) * anisotropyPolar.b;
	#else
		vec2 anisotropyV = anisotropyVector;
	#endif
	material.anisotropy = length( anisotropyV );
	if( material.anisotropy == 0.0 ) {
		anisotropyV = vec2( 1.0, 0.0 );
	} else {
		anisotropyV /= material.anisotropy;
		material.anisotropy = saturate( material.anisotropy );
	}
	material.alphaT = mix( pow2( material.roughness ), 1.0, pow2( material.anisotropy ) );
	material.anisotropyT = tbn[ 0 ] * anisotropyV.x + tbn[ 1 ] * anisotropyV.y;
	material.anisotropyB = tbn[ 1 ] * anisotropyV.x - tbn[ 0 ] * anisotropyV.y;
#endif`,rb=`uniform sampler2D dfgLUT;
struct PhysicalMaterial {
	vec3 diffuseColor;
	vec3 diffuseContribution;
	vec3 specularColor;
	vec3 specularColorBlended;
	float roughness;
	float metalness;
	float specularF90;
	float dispersion;
	#ifdef USE_CLEARCOAT
		float clearcoat;
		float clearcoatRoughness;
		vec3 clearcoatF0;
		float clearcoatF90;
	#endif
	#ifdef USE_IRIDESCENCE
		float iridescence;
		float iridescenceIOR;
		float iridescenceThickness;
		vec3 iridescenceFresnel;
		vec3 iridescenceF0;
		vec3 iridescenceFresnelDielectric;
		vec3 iridescenceFresnelMetallic;
	#endif
	#ifdef USE_SHEEN
		vec3 sheenColor;
		float sheenRoughness;
	#endif
	#ifdef IOR
		float ior;
	#endif
	#ifdef USE_TRANSMISSION
		float transmission;
		float transmissionAlpha;
		float thickness;
		float attenuationDistance;
		vec3 attenuationColor;
	#endif
	#ifdef USE_ANISOTROPY
		float anisotropy;
		float alphaT;
		vec3 anisotropyT;
		vec3 anisotropyB;
	#endif
};
vec3 clearcoatSpecularDirect = vec3( 0.0 );
vec3 clearcoatSpecularIndirect = vec3( 0.0 );
vec3 sheenSpecularDirect = vec3( 0.0 );
vec3 sheenSpecularIndirect = vec3(0.0 );
vec3 Schlick_to_F0( const in vec3 f, const in float f90, const in float dotVH ) {
    float x = clamp( 1.0 - dotVH, 0.0, 1.0 );
    float x2 = x * x;
    float x5 = clamp( x * x2 * x2, 0.0, 0.9999 );
    return ( f - vec3( f90 ) * x5 ) / ( 1.0 - x5 );
}
float V_GGX_SmithCorrelated( const in float alpha, const in float dotNL, const in float dotNV ) {
	float a2 = pow2( alpha );
	float gv = dotNL * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNV ) );
	float gl = dotNV * sqrt( a2 + ( 1.0 - a2 ) * pow2( dotNL ) );
	return 0.5 / max( gv + gl, EPSILON );
}
float D_GGX( const in float alpha, const in float dotNH ) {
	float a2 = pow2( alpha );
	float denom = pow2( dotNH ) * ( a2 - 1.0 ) + 1.0;
	return RECIPROCAL_PI * a2 / pow2( denom );
}
#ifdef USE_ANISOTROPY
	float V_GGX_SmithCorrelated_Anisotropic( const in float alphaT, const in float alphaB, const in float dotTV, const in float dotBV, const in float dotTL, const in float dotBL, const in float dotNV, const in float dotNL ) {
		float gv = dotNL * length( vec3( alphaT * dotTV, alphaB * dotBV, dotNV ) );
		float gl = dotNV * length( vec3( alphaT * dotTL, alphaB * dotBL, dotNL ) );
		return 0.5 / max( gv + gl, EPSILON );
	}
	float D_GGX_Anisotropic( const in float alphaT, const in float alphaB, const in float dotNH, const in float dotTH, const in float dotBH ) {
		float a2 = alphaT * alphaB;
		highp vec3 v = vec3( alphaB * dotTH, alphaT * dotBH, a2 * dotNH );
		highp float v2 = dot( v, v );
		float w2 = a2 / v2;
		return RECIPROCAL_PI * a2 * pow2 ( w2 );
	}
#endif
#ifdef USE_CLEARCOAT
	vec3 BRDF_GGX_Clearcoat( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material) {
		vec3 f0 = material.clearcoatF0;
		float f90 = material.clearcoatF90;
		float roughness = material.clearcoatRoughness;
		float alpha = pow2( roughness );
		vec3 halfDir = normalize( lightDir + viewDir );
		float dotNL = saturate( dot( normal, lightDir ) );
		float dotNV = saturate( dot( normal, viewDir ) );
		float dotNH = saturate( dot( normal, halfDir ) );
		float dotVH = saturate( dot( viewDir, halfDir ) );
		vec3 F = F_Schlick( f0, f90, dotVH );
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
		return F * ( V * D );
	}
#endif
vec3 BRDF_GGX( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 f0 = material.specularColorBlended;
	float f90 = material.specularF90;
	float roughness = material.roughness;
	float alpha = pow2( roughness );
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float dotVH = saturate( dot( viewDir, halfDir ) );
	vec3 F = F_Schlick( f0, f90, dotVH );
	#ifdef USE_IRIDESCENCE
		F = mix( F, material.iridescenceFresnel, material.iridescence );
	#endif
	#ifdef USE_ANISOTROPY
		float dotTL = dot( material.anisotropyT, lightDir );
		float dotTV = dot( material.anisotropyT, viewDir );
		float dotTH = dot( material.anisotropyT, halfDir );
		float dotBL = dot( material.anisotropyB, lightDir );
		float dotBV = dot( material.anisotropyB, viewDir );
		float dotBH = dot( material.anisotropyB, halfDir );
		float V = V_GGX_SmithCorrelated_Anisotropic( material.alphaT, alpha, dotTV, dotBV, dotTL, dotBL, dotNV, dotNL );
		float D = D_GGX_Anisotropic( material.alphaT, alpha, dotNH, dotTH, dotBH );
	#else
		float V = V_GGX_SmithCorrelated( alpha, dotNL, dotNV );
		float D = D_GGX( alpha, dotNH );
	#endif
	return F * ( V * D );
}
vec2 LTC_Uv( const in vec3 N, const in vec3 V, const in float roughness ) {
	const float LUT_SIZE = 64.0;
	const float LUT_SCALE = ( LUT_SIZE - 1.0 ) / LUT_SIZE;
	const float LUT_BIAS = 0.5 / LUT_SIZE;
	float dotNV = saturate( dot( N, V ) );
	vec2 uv = vec2( roughness, sqrt( 1.0 - dotNV ) );
	uv = uv * LUT_SCALE + LUT_BIAS;
	return uv;
}
float LTC_ClippedSphereFormFactor( const in vec3 f ) {
	float l = length( f );
	return max( ( l * l + f.z ) / ( l + 1.0 ), 0.0 );
}
vec3 LTC_EdgeVectorFormFactor( const in vec3 v1, const in vec3 v2 ) {
	float x = dot( v1, v2 );
	float y = abs( x );
	float a = 0.8543985 + ( 0.4965155 + 0.0145206 * y ) * y;
	float b = 3.4175940 + ( 4.1616724 + y ) * y;
	float v = a / b;
	float theta_sintheta = ( x > 0.0 ) ? v : 0.5 * inversesqrt( max( 1.0 - x * x, 1e-7 ) ) - v;
	return cross( v1, v2 ) * theta_sintheta;
}
vec3 LTC_Evaluate( const in vec3 N, const in vec3 V, const in vec3 P, const in mat3 mInv, const in vec3 rectCoords[ 4 ] ) {
	vec3 v1 = rectCoords[ 1 ] - rectCoords[ 0 ];
	vec3 v2 = rectCoords[ 3 ] - rectCoords[ 0 ];
	vec3 lightNormal = cross( v1, v2 );
	if( dot( lightNormal, P - rectCoords[ 0 ] ) < 0.0 ) return vec3( 0.0 );
	vec3 T1, T2;
	T1 = normalize( V - N * dot( V, N ) );
	T2 = - cross( N, T1 );
	mat3 mat = mInv * transpose( mat3( T1, T2, N ) );
	vec3 coords[ 4 ];
	coords[ 0 ] = mat * ( rectCoords[ 0 ] - P );
	coords[ 1 ] = mat * ( rectCoords[ 1 ] - P );
	coords[ 2 ] = mat * ( rectCoords[ 2 ] - P );
	coords[ 3 ] = mat * ( rectCoords[ 3 ] - P );
	coords[ 0 ] = normalize( coords[ 0 ] );
	coords[ 1 ] = normalize( coords[ 1 ] );
	coords[ 2 ] = normalize( coords[ 2 ] );
	coords[ 3 ] = normalize( coords[ 3 ] );
	vec3 vectorFormFactor = vec3( 0.0 );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 0 ], coords[ 1 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 1 ], coords[ 2 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 2 ], coords[ 3 ] );
	vectorFormFactor += LTC_EdgeVectorFormFactor( coords[ 3 ], coords[ 0 ] );
	float result = LTC_ClippedSphereFormFactor( vectorFormFactor );
	return vec3( result );
}
#if defined( USE_SHEEN )
float D_Charlie( float roughness, float dotNH ) {
	float alpha = pow2( roughness );
	float invAlpha = 1.0 / alpha;
	float cos2h = dotNH * dotNH;
	float sin2h = max( 1.0 - cos2h, 0.0078125 );
	return ( 2.0 + invAlpha ) * pow( sin2h, invAlpha * 0.5 ) / ( 2.0 * PI );
}
float V_Neubelt( float dotNV, float dotNL ) {
	return saturate( 1.0 / ( 4.0 * ( dotNL + dotNV - dotNL * dotNV ) ) );
}
vec3 BRDF_Sheen( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, vec3 sheenColor, const in float sheenRoughness ) {
	vec3 halfDir = normalize( lightDir + viewDir );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	float dotNH = saturate( dot( normal, halfDir ) );
	float D = D_Charlie( sheenRoughness, dotNH );
	float V = V_Neubelt( dotNV, dotNL );
	return sheenColor * ( D * V );
}
#endif
float IBLSheenBRDF( const in vec3 normal, const in vec3 viewDir, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	float r2 = roughness * roughness;
	float rInv = 1.0 / ( roughness + 0.1 );
	float a = -1.9362 + 1.0678 * roughness + 0.4573 * r2 - 0.8469 * rInv;
	float b = -0.6014 + 0.5538 * roughness - 0.4670 * r2 - 0.1255 * rInv;
	float DG = exp( a * dotNV + b );
	return saturate( DG );
}
vec3 EnvironmentBRDF( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness ) {
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 fab = texture2D( dfgLUT, vec2( roughness, dotNV ) ).rg;
	return specularColor * fab.x + specularF90 * fab.y;
}
#ifdef USE_IRIDESCENCE
void computeMultiscatteringIridescence( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float iridescence, const in vec3 iridescenceF0, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#else
void computeMultiscattering( const in vec3 normal, const in vec3 viewDir, const in vec3 specularColor, const in float specularF90, const in float roughness, inout vec3 singleScatter, inout vec3 multiScatter ) {
#endif
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 fab = texture2D( dfgLUT, vec2( roughness, dotNV ) ).rg;
	#ifdef USE_IRIDESCENCE
		vec3 Fr = mix( specularColor, iridescenceF0, iridescence );
	#else
		vec3 Fr = specularColor;
	#endif
	vec3 FssEss = Fr * fab.x + specularF90 * fab.y;
	float Ess = fab.x + fab.y;
	float Ems = 1.0 - Ess;
	vec3 Favg = Fr + ( 1.0 - Fr ) * 0.047619;	vec3 Fms = FssEss * Favg / ( 1.0 - Ems * Favg );
	singleScatter += FssEss;
	multiScatter += Fms * Ems;
}
vec3 BRDF_GGX_Multiscatter( const in vec3 lightDir, const in vec3 viewDir, const in vec3 normal, const in PhysicalMaterial material ) {
	vec3 singleScatter = BRDF_GGX( lightDir, viewDir, normal, material );
	float dotNL = saturate( dot( normal, lightDir ) );
	float dotNV = saturate( dot( normal, viewDir ) );
	vec2 dfgV = texture2D( dfgLUT, vec2( material.roughness, dotNV ) ).rg;
	vec2 dfgL = texture2D( dfgLUT, vec2( material.roughness, dotNL ) ).rg;
	vec3 FssEss_V = material.specularColorBlended * dfgV.x + material.specularF90 * dfgV.y;
	vec3 FssEss_L = material.specularColorBlended * dfgL.x + material.specularF90 * dfgL.y;
	float Ess_V = dfgV.x + dfgV.y;
	float Ess_L = dfgL.x + dfgL.y;
	float Ems_V = 1.0 - Ess_V;
	float Ems_L = 1.0 - Ess_L;
	vec3 Favg = material.specularColorBlended + ( 1.0 - material.specularColorBlended ) * 0.047619;
	vec3 Fms = FssEss_V * FssEss_L * Favg / ( 1.0 - Ems_V * Ems_L * Favg + EPSILON );
	float compensationFactor = Ems_V * Ems_L;
	vec3 multiScatter = Fms * compensationFactor;
	return singleScatter + multiScatter;
}
#if NUM_RECT_AREA_LIGHTS > 0
	void RE_Direct_RectArea_Physical( const in RectAreaLight rectAreaLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
		vec3 normal = geometryNormal;
		vec3 viewDir = geometryViewDir;
		vec3 position = geometryPosition;
		vec3 lightPos = rectAreaLight.position;
		vec3 halfWidth = rectAreaLight.halfWidth;
		vec3 halfHeight = rectAreaLight.halfHeight;
		vec3 lightColor = rectAreaLight.color;
		float roughness = material.roughness;
		vec3 rectCoords[ 4 ];
		rectCoords[ 0 ] = lightPos + halfWidth - halfHeight;		rectCoords[ 1 ] = lightPos - halfWidth - halfHeight;
		rectCoords[ 2 ] = lightPos - halfWidth + halfHeight;
		rectCoords[ 3 ] = lightPos + halfWidth + halfHeight;
		vec2 uv = LTC_Uv( normal, viewDir, roughness );
		vec4 t1 = texture2D( ltc_1, uv );
		vec4 t2 = texture2D( ltc_2, uv );
		mat3 mInv = mat3(
			vec3( t1.x, 0, t1.y ),
			vec3(    0, 1,    0 ),
			vec3( t1.z, 0, t1.w )
		);
		vec3 fresnel = ( material.specularColorBlended * t2.x + ( material.specularF90 - material.specularColorBlended ) * t2.y );
		reflectedLight.directSpecular += lightColor * fresnel * LTC_Evaluate( normal, viewDir, position, mInv, rectCoords );
		reflectedLight.directDiffuse += lightColor * material.diffuseContribution * LTC_Evaluate( normal, viewDir, position, mat3( 1.0 ), rectCoords );
		#ifdef USE_CLEARCOAT
			vec3 Ncc = geometryClearcoatNormal;
			vec2 uvClearcoat = LTC_Uv( Ncc, viewDir, material.clearcoatRoughness );
			vec4 t1Clearcoat = texture2D( ltc_1, uvClearcoat );
			vec4 t2Clearcoat = texture2D( ltc_2, uvClearcoat );
			mat3 mInvClearcoat = mat3(
				vec3( t1Clearcoat.x, 0, t1Clearcoat.y ),
				vec3(             0, 1,             0 ),
				vec3( t1Clearcoat.z, 0, t1Clearcoat.w )
			);
			vec3 fresnelClearcoat = material.clearcoatF0 * t2Clearcoat.x + ( material.clearcoatF90 - material.clearcoatF0 ) * t2Clearcoat.y;
			clearcoatSpecularDirect += lightColor * fresnelClearcoat * LTC_Evaluate( Ncc, viewDir, position, mInvClearcoat, rectCoords );
		#endif
	}
#endif
void RE_Direct_Physical( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	float dotNL = saturate( dot( geometryNormal, directLight.direction ) );
	vec3 irradiance = dotNL * directLight.color;
	#ifdef USE_CLEARCOAT
		float dotNLcc = saturate( dot( geometryClearcoatNormal, directLight.direction ) );
		vec3 ccIrradiance = dotNLcc * directLight.color;
		clearcoatSpecularDirect += ccIrradiance * BRDF_GGX_Clearcoat( directLight.direction, geometryViewDir, geometryClearcoatNormal, material );
	#endif
	#ifdef USE_SHEEN
 
 		sheenSpecularDirect += irradiance * BRDF_Sheen( directLight.direction, geometryViewDir, geometryNormal, material.sheenColor, material.sheenRoughness );
 
 		float sheenAlbedoV = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
 		float sheenAlbedoL = IBLSheenBRDF( geometryNormal, directLight.direction, material.sheenRoughness );
 
 		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * max( sheenAlbedoV, sheenAlbedoL );
 
 		irradiance *= sheenEnergyComp;
 
 	#endif
	reflectedLight.directSpecular += irradiance * BRDF_GGX_Multiscatter( directLight.direction, geometryViewDir, geometryNormal, material );
	reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseContribution );
}
void RE_IndirectDiffuse_Physical( const in vec3 irradiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight ) {
	vec3 diffuse = irradiance * BRDF_Lambert( material.diffuseContribution );
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		diffuse *= sheenEnergyComp;
	#endif
	reflectedLight.indirectDiffuse += diffuse;
}
void RE_IndirectSpecular_Physical( const in vec3 radiance, const in vec3 irradiance, const in vec3 clearcoatRadiance, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in PhysicalMaterial material, inout ReflectedLight reflectedLight) {
	#ifdef USE_CLEARCOAT
		clearcoatSpecularIndirect += clearcoatRadiance * EnvironmentBRDF( geometryClearcoatNormal, geometryViewDir, material.clearcoatF0, material.clearcoatF90, material.clearcoatRoughness );
	#endif
	#ifdef USE_SHEEN
		sheenSpecularIndirect += irradiance * material.sheenColor * IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness ) * RECIPROCAL_PI;
 	#endif
	vec3 singleScatteringDielectric = vec3( 0.0 );
	vec3 multiScatteringDielectric = vec3( 0.0 );
	vec3 singleScatteringMetallic = vec3( 0.0 );
	vec3 multiScatteringMetallic = vec3( 0.0 );
	#ifdef USE_IRIDESCENCE
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.iridescence, material.iridescenceFresnelDielectric, material.roughness, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscatteringIridescence( geometryNormal, geometryViewDir, material.diffuseColor, material.specularF90, material.iridescence, material.iridescenceFresnelMetallic, material.roughness, singleScatteringMetallic, multiScatteringMetallic );
	#else
		computeMultiscattering( geometryNormal, geometryViewDir, material.specularColor, material.specularF90, material.roughness, singleScatteringDielectric, multiScatteringDielectric );
		computeMultiscattering( geometryNormal, geometryViewDir, material.diffuseColor, material.specularF90, material.roughness, singleScatteringMetallic, multiScatteringMetallic );
	#endif
	vec3 singleScattering = mix( singleScatteringDielectric, singleScatteringMetallic, material.metalness );
	vec3 multiScattering = mix( multiScatteringDielectric, multiScatteringMetallic, material.metalness );
	vec3 totalScatteringDielectric = singleScatteringDielectric + multiScatteringDielectric;
	vec3 diffuse = material.diffuseContribution * ( 1.0 - totalScatteringDielectric );
	vec3 cosineWeightedIrradiance = irradiance * RECIPROCAL_PI;
	vec3 indirectSpecular = radiance * singleScattering;
	indirectSpecular += multiScattering * cosineWeightedIrradiance;
	vec3 indirectDiffuse = diffuse * cosineWeightedIrradiance;
	#ifdef USE_SHEEN
		float sheenAlbedo = IBLSheenBRDF( geometryNormal, geometryViewDir, material.sheenRoughness );
		float sheenEnergyComp = 1.0 - max3( material.sheenColor ) * sheenAlbedo;
		indirectSpecular *= sheenEnergyComp;
		indirectDiffuse *= sheenEnergyComp;
	#endif
	reflectedLight.indirectSpecular += indirectSpecular;
	reflectedLight.indirectDiffuse += indirectDiffuse;
}
#define RE_Direct				RE_Direct_Physical
#define RE_Direct_RectArea		RE_Direct_RectArea_Physical
#define RE_IndirectDiffuse		RE_IndirectDiffuse_Physical
#define RE_IndirectSpecular		RE_IndirectSpecular_Physical
float computeSpecularOcclusion( const in float dotNV, const in float ambientOcclusion, const in float roughness ) {
	return saturate( pow( dotNV + ambientOcclusion, exp2( - 16.0 * roughness - 1.0 ) ) - 1.0 + ambientOcclusion );
}`,ob=`
vec3 geometryPosition = - vViewPosition;
vec3 geometryNormal = normal;
vec3 geometryViewDir = ( isOrthographic ) ? vec3( 0, 0, 1 ) : normalize( vViewPosition );
vec3 geometryClearcoatNormal = vec3( 0.0 );
#ifdef USE_CLEARCOAT
	geometryClearcoatNormal = clearcoatNormal;
#endif
#ifdef USE_IRIDESCENCE
	float dotNVi = saturate( dot( normal, geometryViewDir ) );
	if ( material.iridescenceThickness == 0.0 ) {
		material.iridescence = 0.0;
	} else {
		material.iridescence = saturate( material.iridescence );
	}
	if ( material.iridescence > 0.0 ) {
		material.iridescenceFresnelDielectric = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.specularColor );
		material.iridescenceFresnelMetallic = evalIridescence( 1.0, material.iridescenceIOR, dotNVi, material.iridescenceThickness, material.diffuseColor );
		material.iridescenceFresnel = mix( material.iridescenceFresnelDielectric, material.iridescenceFresnelMetallic, material.metalness );
		material.iridescenceF0 = Schlick_to_F0( material.iridescenceFresnel, 1.0, dotNVi );
	}
#endif
IncidentLight directLight;
#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	PointLight pointLight;
	#if defined( USE_SHADOWMAP ) && NUM_POINT_LIGHT_SHADOWS > 0
	PointLightShadow pointLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		pointLight = pointLights[ i ];
		getPointLightInfo( pointLight, geometryPosition, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_POINT_LIGHT_SHADOWS ) && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
		pointLightShadow = pointLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getPointShadow( pointShadowMap[ i ], pointLightShadow.shadowMapSize, pointLightShadow.shadowIntensity, pointLightShadow.shadowBias, pointLightShadow.shadowRadius, vPointShadowCoord[ i ], pointLightShadow.shadowCameraNear, pointLightShadow.shadowCameraFar ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	SpotLight spotLight;
	vec4 spotColor;
	vec3 spotLightCoord;
	bool inSpotLightMap;
	#if defined( USE_SHADOWMAP ) && NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		spotLight = spotLights[ i ];
		getSpotLightInfo( spotLight, geometryPosition, directLight );
		#if ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#define SPOT_LIGHT_MAP_INDEX UNROLLED_LOOP_INDEX
		#elif ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		#define SPOT_LIGHT_MAP_INDEX NUM_SPOT_LIGHT_MAPS
		#else
		#define SPOT_LIGHT_MAP_INDEX ( UNROLLED_LOOP_INDEX - NUM_SPOT_LIGHT_SHADOWS + NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS )
		#endif
		#if ( SPOT_LIGHT_MAP_INDEX < NUM_SPOT_LIGHT_MAPS )
			spotLightCoord = vSpotLightCoord[ i ].xyz / vSpotLightCoord[ i ].w;
			inSpotLightMap = all( lessThan( abs( spotLightCoord * 2. - 1. ), vec3( 1.0 ) ) );
			spotColor = texture2D( spotLightMap[ SPOT_LIGHT_MAP_INDEX ], spotLightCoord.xy );
			directLight.color = inSpotLightMap ? directLight.color * spotColor.rgb : directLight.color;
		#endif
		#undef SPOT_LIGHT_MAP_INDEX
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
		spotLightShadow = spotLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( spotShadowMap[ i ], spotLightShadow.shadowMapSize, spotLightShadow.shadowIntensity, spotLightShadow.shadowBias, spotLightShadow.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	DirectionalLight directionalLight;
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLightShadow;
	#endif
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHTS; i ++ ) {
		directionalLight = directionalLights[ i ];
		getDirectionalLightInfo( directionalLight, directLight );
		#if defined( USE_SHADOWMAP ) && ( UNROLLED_LOOP_INDEX < NUM_DIR_LIGHT_SHADOWS )
		directionalLightShadow = directionalLightShadows[ i ];
		directLight.color *= ( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap[ i ], directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, directionalLightShadow.shadowBias, directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#endif
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	RectAreaLight rectAreaLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		rectAreaLight = rectAreaLights[ i ];
		RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
	}
	#pragma unroll_loop_end
#endif
#if defined( RE_IndirectDiffuse )
	vec3 iblIrradiance = vec3( 0.0 );
	vec3 irradiance = getAmbientLightIrradiance( ambientLightColor );
	#if defined( USE_LIGHT_PROBES )
		irradiance += getLightProbeIrradiance( lightProbe, geometryNormal );
	#endif
	#if ( NUM_HEMI_LIGHTS > 0 )
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_HEMI_LIGHTS; i ++ ) {
			irradiance += getHemisphereLightIrradiance( hemisphereLights[ i ], geometryNormal );
		}
		#pragma unroll_loop_end
	#endif
	#ifdef USE_LIGHT_PROBES_GRID
		vec3 probeWorldPos = ( ( vec4( geometryPosition, 1.0 ) - viewMatrix[ 3 ] ) * viewMatrix ).xyz;
		vec3 probeWorldNormal = inverseTransformDirection( geometryNormal, viewMatrix );
		irradiance += getLightProbeGridIrradiance( probeWorldPos, probeWorldNormal );
	#endif
#endif
#if defined( RE_IndirectSpecular )
	vec3 radiance = vec3( 0.0 );
	vec3 clearcoatRadiance = vec3( 0.0 );
#endif`,ab=`#if defined( RE_IndirectDiffuse )
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		vec3 lightMapIrradiance = lightMapTexel.rgb * lightMapIntensity;
		irradiance += lightMapIrradiance;
	#endif
	#if defined( USE_ENVMAP ) && defined( ENVMAP_TYPE_CUBE_UV )
		#if defined( STANDARD ) || defined( LAMBERT ) || defined( PHONG )
			iblIrradiance += getIBLIrradiance( geometryNormal );
		#endif
	#endif
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
	#ifdef USE_ANISOTROPY
		radiance += getIBLAnisotropyRadiance( geometryViewDir, geometryNormal, material.roughness, material.anisotropyB, material.anisotropy );
	#else
		radiance += getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
	#endif
	#ifdef USE_CLEARCOAT
		clearcoatRadiance += getIBLRadiance( geometryViewDir, geometryClearcoatNormal, material.clearcoatRoughness );
	#endif
#endif`,lb=`#if defined( RE_IndirectDiffuse )
	#if defined( LAMBERT ) || defined( PHONG )
		irradiance += iblIrradiance;
	#endif
	RE_IndirectDiffuse( irradiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif
#if defined( RE_IndirectSpecular )
	RE_IndirectSpecular( radiance, iblIrradiance, clearcoatRadiance, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
#endif`,cb=`#ifdef USE_LIGHT_PROBES_GRID
uniform highp sampler3D probesSH;
uniform vec3 probesMin;
uniform vec3 probesMax;
uniform vec3 probesResolution;
vec3 getLightProbeGridIrradiance( vec3 worldPos, vec3 worldNormal ) {
	vec3 res = probesResolution;
	vec3 gridRange = probesMax - probesMin;
	vec3 resMinusOne = res - 1.0;
	vec3 probeSpacing = gridRange / resMinusOne;
	vec3 samplePos = worldPos + worldNormal * probeSpacing * 0.5;
	vec3 uvw = clamp( ( samplePos - probesMin ) / gridRange, 0.0, 1.0 );
	uvw = uvw * resMinusOne / res + 0.5 / res;
	float nz          = res.z;
	float paddedSlices = nz + 2.0;
	float atlasDepth  = 7.0 * paddedSlices;
	float uvZBase     = uvw.z * nz + 1.0;
	vec4 s0 = texture( probesSH, vec3( uvw.xy, ( uvZBase                       ) / atlasDepth ) );
	vec4 s1 = texture( probesSH, vec3( uvw.xy, ( uvZBase +       paddedSlices   ) / atlasDepth ) );
	vec4 s2 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 2.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s3 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 3.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s4 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 4.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s5 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 5.0 * paddedSlices   ) / atlasDepth ) );
	vec4 s6 = texture( probesSH, vec3( uvw.xy, ( uvZBase + 6.0 * paddedSlices   ) / atlasDepth ) );
	vec3 c0 = s0.xyz;
	vec3 c1 = vec3( s0.w, s1.xy );
	vec3 c2 = vec3( s1.zw, s2.x );
	vec3 c3 = s2.yzw;
	vec3 c4 = s3.xyz;
	vec3 c5 = vec3( s3.w, s4.xy );
	vec3 c6 = vec3( s4.zw, s5.x );
	vec3 c7 = s5.yzw;
	vec3 c8 = s6.xyz;
	float x = worldNormal.x, y = worldNormal.y, z = worldNormal.z;
	vec3 result = c0 * 0.886227;
	result += c1 * 2.0 * 0.511664 * y;
	result += c2 * 2.0 * 0.511664 * z;
	result += c3 * 2.0 * 0.511664 * x;
	result += c4 * 2.0 * 0.429043 * x * y;
	result += c5 * 2.0 * 0.429043 * y * z;
	result += c6 * ( 0.743125 * z * z - 0.247708 );
	result += c7 * 2.0 * 0.429043 * x * z;
	result += c8 * 0.429043 * ( x * x - y * y );
	return max( result, vec3( 0.0 ) );
}
#endif`,ub=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	gl_FragDepth = vIsPerspective == 0.0 ? gl_FragCoord.z : log2( vFragDepth ) * logDepthBufFC * 0.5;
#endif`,db=`#if defined( USE_LOGARITHMIC_DEPTH_BUFFER )
	uniform float logDepthBufFC;
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,fb=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	varying float vFragDepth;
	varying float vIsPerspective;
#endif`,hb=`#ifdef USE_LOGARITHMIC_DEPTH_BUFFER
	vFragDepth = 1.0 + gl_Position.w;
	vIsPerspective = float( isPerspectiveMatrix( projectionMatrix ) );
#endif`,pb=`#ifdef USE_MAP
	vec4 sampledDiffuseColor = texture2D( map, vMapUv );
	#ifdef DECODE_VIDEO_TEXTURE
		sampledDiffuseColor = sRGBTransferEOTF( sampledDiffuseColor );
	#endif
	diffuseColor *= sampledDiffuseColor;
#endif`,mb=`#ifdef USE_MAP
	uniform sampler2D map;
#endif`,gb=`#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
	#if defined( USE_POINTS_UV )
		vec2 uv = vUv;
	#else
		vec2 uv = ( uvTransform * vec3( gl_PointCoord.x, 1.0 - gl_PointCoord.y, 1 ) ).xy;
	#endif
#endif
#ifdef USE_MAP
	diffuseColor *= texture2D( map, uv );
#endif
#ifdef USE_ALPHAMAP
	diffuseColor.a *= texture2D( alphaMap, uv ).g;
#endif`,_b=`#if defined( USE_POINTS_UV )
	varying vec2 vUv;
#else
	#if defined( USE_MAP ) || defined( USE_ALPHAMAP )
		uniform mat3 uvTransform;
	#endif
#endif
#ifdef USE_MAP
	uniform sampler2D map;
#endif
#ifdef USE_ALPHAMAP
	uniform sampler2D alphaMap;
#endif`,vb=`float metalnessFactor = metalness;
#ifdef USE_METALNESSMAP
	vec4 texelMetalness = texture2D( metalnessMap, vMetalnessMapUv );
	metalnessFactor *= texelMetalness.b;
#endif`,xb=`#ifdef USE_METALNESSMAP
	uniform sampler2D metalnessMap;
#endif`,Sb=`#ifdef USE_INSTANCING_MORPH
	float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	float morphTargetBaseInfluence = texelFetch( morphTexture, ivec2( 0, gl_InstanceID ), 0 ).r;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		morphTargetInfluences[i] =  texelFetch( morphTexture, ivec2( i + 1, gl_InstanceID ), 0 ).r;
	}
#endif`,Mb=`#if defined( USE_MORPHCOLORS )
	vColor *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		#if defined( USE_COLOR_ALPHA )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ) * morphTargetInfluences[ i ];
		#elif defined( USE_COLOR )
			if ( morphTargetInfluences[ i ] != 0.0 ) vColor += getMorph( gl_VertexID, i, 2 ).rgb * morphTargetInfluences[ i ];
		#endif
	}
#endif`,yb=`#ifdef USE_MORPHNORMALS
	objectNormal *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) objectNormal += getMorph( gl_VertexID, i, 1 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,bb=`#ifdef USE_MORPHTARGETS
	#ifndef USE_INSTANCING_MORPH
		uniform float morphTargetBaseInfluence;
		uniform float morphTargetInfluences[ MORPHTARGETS_COUNT ];
	#endif
	uniform sampler2DArray morphTargetsTexture;
	uniform ivec2 morphTargetsTextureSize;
	vec4 getMorph( const in int vertexIndex, const in int morphTargetIndex, const in int offset ) {
		int texelIndex = vertexIndex * MORPHTARGETS_TEXTURE_STRIDE + offset;
		int y = texelIndex / morphTargetsTextureSize.x;
		int x = texelIndex - y * morphTargetsTextureSize.x;
		ivec3 morphUV = ivec3( x, y, morphTargetIndex );
		return texelFetch( morphTargetsTexture, morphUV, 0 );
	}
#endif`,Eb=`#ifdef USE_MORPHTARGETS
	transformed *= morphTargetBaseInfluence;
	for ( int i = 0; i < MORPHTARGETS_COUNT; i ++ ) {
		if ( morphTargetInfluences[ i ] != 0.0 ) transformed += getMorph( gl_VertexID, i, 0 ).xyz * morphTargetInfluences[ i ];
	}
#endif`,Tb=`float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;
#ifdef FLAT_SHADED
	vec3 fdx = dFdx( vViewPosition );
	vec3 fdy = dFdy( vViewPosition );
	vec3 normal = normalize( cross( fdx, fdy ) );
#else
	vec3 normal = normalize( vNormal );
	#ifdef DOUBLE_SIDED
		normal *= faceDirection;
	#endif
#endif
#if defined( USE_NORMALMAP_TANGENTSPACE ) || defined( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY )
	#ifdef USE_TANGENT
		mat3 tbn = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn = getTangentFrame( - vViewPosition, normal,
		#if defined( USE_NORMALMAP )
			vNormalMapUv
		#elif defined( USE_CLEARCOAT_NORMALMAP )
			vClearcoatNormalMapUv
		#else
			vUv
		#endif
		);
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn[0] *= faceDirection;
		tbn[1] *= faceDirection;
	#endif
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	#ifdef USE_TANGENT
		mat3 tbn2 = mat3( normalize( vTangent ), normalize( vBitangent ), normal );
	#else
		mat3 tbn2 = getTangentFrame( - vViewPosition, normal, vClearcoatNormalMapUv );
	#endif
	#if defined( DOUBLE_SIDED ) && ! defined( FLAT_SHADED )
		tbn2[0] *= faceDirection;
		tbn2[1] *= faceDirection;
	#endif
#endif
vec3 nonPerturbedNormal = normal;`,Ab=`#ifdef USE_NORMALMAP_OBJECTSPACE
	normal = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#ifdef FLIP_SIDED
		normal = - normal;
	#endif
	#ifdef DOUBLE_SIDED
		normal = normal * faceDirection;
	#endif
	normal = normalize( normalMatrix * normal );
#elif defined( USE_NORMALMAP_TANGENTSPACE )
	vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;
	#if defined( USE_PACKED_NORMALMAP )
		mapN = vec3( mapN.xy, sqrt( saturate( 1.0 - dot( mapN.xy, mapN.xy ) ) ) );
	#endif
	mapN.xy *= normalScale;
	normal = normalize( tbn * mapN );
#elif defined( USE_BUMPMAP )
	normal = perturbNormalArb( - vViewPosition, normal, dHdxy_fwd(), faceDirection );
#endif`,wb=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Cb=`#ifndef FLAT_SHADED
	varying vec3 vNormal;
	#ifdef USE_TANGENT
		varying vec3 vTangent;
		varying vec3 vBitangent;
	#endif
#endif`,Rb=`#ifndef FLAT_SHADED
	vNormal = normalize( transformedNormal );
	#ifdef USE_TANGENT
		vTangent = normalize( transformedTangent );
		vBitangent = normalize( cross( vNormal, vTangent ) * tangent.w );
	#endif
#endif`,Pb=`#ifdef USE_NORMALMAP
	uniform sampler2D normalMap;
	uniform vec2 normalScale;
#endif
#ifdef USE_NORMALMAP_OBJECTSPACE
	uniform mat3 normalMatrix;
#endif
#if ! defined ( USE_TANGENT ) && ( defined ( USE_NORMALMAP_TANGENTSPACE ) || defined ( USE_CLEARCOAT_NORMALMAP ) || defined( USE_ANISOTROPY ) )
	mat3 getTangentFrame( vec3 eye_pos, vec3 surf_norm, vec2 uv ) {
		vec3 q0 = dFdx( eye_pos.xyz );
		vec3 q1 = dFdy( eye_pos.xyz );
		vec2 st0 = dFdx( uv.st );
		vec2 st1 = dFdy( uv.st );
		vec3 N = surf_norm;
		vec3 q1perp = cross( q1, N );
		vec3 q0perp = cross( N, q0 );
		vec3 T = q1perp * st0.x + q0perp * st1.x;
		vec3 B = q1perp * st0.y + q0perp * st1.y;
		float det = max( dot( T, T ), dot( B, B ) );
		float scale = ( det == 0.0 ) ? 0.0 : inversesqrt( det );
		return mat3( T * scale, B * scale, N );
	}
#endif`,Ib=`#ifdef USE_CLEARCOAT
	vec3 clearcoatNormal = nonPerturbedNormal;
#endif`,Lb=`#ifdef USE_CLEARCOAT_NORMALMAP
	vec3 clearcoatMapN = texture2D( clearcoatNormalMap, vClearcoatNormalMapUv ).xyz * 2.0 - 1.0;
	clearcoatMapN.xy *= clearcoatNormalScale;
	clearcoatNormal = normalize( tbn2 * clearcoatMapN );
#endif`,Db=`#ifdef USE_CLEARCOATMAP
	uniform sampler2D clearcoatMap;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform sampler2D clearcoatNormalMap;
	uniform vec2 clearcoatNormalScale;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform sampler2D clearcoatRoughnessMap;
#endif`,Nb=`#ifdef USE_IRIDESCENCEMAP
	uniform sampler2D iridescenceMap;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform sampler2D iridescenceThicknessMap;
#endif`,Ub=`#ifdef OPAQUE
diffuseColor.a = 1.0;
#endif
#ifdef USE_TRANSMISSION
diffuseColor.a *= material.transmissionAlpha;
#endif
gl_FragColor = vec4( outgoingLight, diffuseColor.a );`,Fb=`vec3 packNormalToRGB( const in vec3 normal ) {
	return normalize( normal ) * 0.5 + 0.5;
}
vec3 unpackRGBToNormal( const in vec3 rgb ) {
	return 2.0 * rgb.xyz - 1.0;
}
const float PackUpscale = 256. / 255.;const float UnpackDownscale = 255. / 256.;const float ShiftRight8 = 1. / 256.;
const float Inv255 = 1. / 255.;
const vec4 PackFactors = vec4( 1.0, 256.0, 256.0 * 256.0, 256.0 * 256.0 * 256.0 );
const vec2 UnpackFactors2 = vec2( UnpackDownscale, 1.0 / PackFactors.g );
const vec3 UnpackFactors3 = vec3( UnpackDownscale / PackFactors.rg, 1.0 / PackFactors.b );
const vec4 UnpackFactors4 = vec4( UnpackDownscale / PackFactors.rgb, 1.0 / PackFactors.a );
vec4 packDepthToRGBA( const in float v ) {
	if( v <= 0.0 )
		return vec4( 0., 0., 0., 0. );
	if( v >= 1.0 )
		return vec4( 1., 1., 1., 1. );
	float vuf;
	float af = modf( v * PackFactors.a, vuf );
	float bf = modf( vuf * ShiftRight8, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec4( vuf * Inv255, gf * PackUpscale, bf * PackUpscale, af );
}
vec3 packDepthToRGB( const in float v ) {
	if( v <= 0.0 )
		return vec3( 0., 0., 0. );
	if( v >= 1.0 )
		return vec3( 1., 1., 1. );
	float vuf;
	float bf = modf( v * PackFactors.b, vuf );
	float gf = modf( vuf * ShiftRight8, vuf );
	return vec3( vuf * Inv255, gf * PackUpscale, bf );
}
vec2 packDepthToRG( const in float v ) {
	if( v <= 0.0 )
		return vec2( 0., 0. );
	if( v >= 1.0 )
		return vec2( 1., 1. );
	float vuf;
	float gf = modf( v * 256., vuf );
	return vec2( vuf * Inv255, gf );
}
float unpackRGBAToDepth( const in vec4 v ) {
	return dot( v, UnpackFactors4 );
}
float unpackRGBToDepth( const in vec3 v ) {
	return dot( v, UnpackFactors3 );
}
float unpackRGToDepth( const in vec2 v ) {
	return v.r * UnpackFactors2.r + v.g * UnpackFactors2.g;
}
vec4 pack2HalfToRGBA( const in vec2 v ) {
	vec4 r = vec4( v.x, fract( v.x * 255.0 ), v.y, fract( v.y * 255.0 ) );
	return vec4( r.x - r.y / 255.0, r.y, r.z - r.w / 255.0, r.w );
}
vec2 unpackRGBATo2Half( const in vec4 v ) {
	return vec2( v.x + ( v.y / 255.0 ), v.z + ( v.w / 255.0 ) );
}
float viewZToOrthographicDepth( const in float viewZ, const in float near, const in float far ) {
	return ( viewZ + near ) / ( near - far );
}
float orthographicDepthToViewZ( const in float depth, const in float near, const in float far ) {
	#ifdef USE_REVERSED_DEPTH_BUFFER
	
		return depth * ( far - near ) - far;
	#else
		return depth * ( near - far ) - near;
	#endif
}
float viewZToPerspectiveDepth( const in float viewZ, const in float near, const in float far ) {
	return ( ( near + viewZ ) * far ) / ( ( far - near ) * viewZ );
}
float perspectiveDepthToViewZ( const in float depth, const in float near, const in float far ) {
	
	#ifdef USE_REVERSED_DEPTH_BUFFER
		return ( near * far ) / ( ( near - far ) * depth - near );
	#else
		return ( near * far ) / ( ( far - near ) * depth - far );
	#endif
}`,Ob=`#ifdef PREMULTIPLIED_ALPHA
	gl_FragColor.rgb *= gl_FragColor.a;
#endif`,Bb=`vec4 mvPosition = vec4( transformed, 1.0 );
#ifdef USE_BATCHING
	mvPosition = batchingMatrix * mvPosition;
#endif
#ifdef USE_INSTANCING
	mvPosition = instanceMatrix * mvPosition;
#endif
mvPosition = modelViewMatrix * mvPosition;
gl_Position = projectionMatrix * mvPosition;`,kb=`#ifdef DITHERING
	gl_FragColor.rgb = dithering( gl_FragColor.rgb );
#endif`,Vb=`#ifdef DITHERING
	vec3 dithering( vec3 color ) {
		float grid_position = rand( gl_FragCoord.xy );
		vec3 dither_shift_RGB = vec3( 0.25 / 255.0, -0.25 / 255.0, 0.25 / 255.0 );
		dither_shift_RGB = mix( 2.0 * dither_shift_RGB, -2.0 * dither_shift_RGB, grid_position );
		return color + dither_shift_RGB;
	}
#endif`,zb=`float roughnessFactor = roughness;
#ifdef USE_ROUGHNESSMAP
	vec4 texelRoughness = texture2D( roughnessMap, vRoughnessMapUv );
	roughnessFactor *= texelRoughness.g;
#endif`,Gb=`#ifdef USE_ROUGHNESSMAP
	uniform sampler2D roughnessMap;
#endif`,Hb=`#if NUM_SPOT_LIGHT_COORDS > 0
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#if NUM_SPOT_LIGHT_MAPS > 0
	uniform sampler2D spotLightMap[ NUM_SPOT_LIGHT_MAPS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#else
			uniform sampler2D directionalShadowMap[ NUM_DIR_LIGHT_SHADOWS ];
		#endif
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform sampler2DShadow spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#else
			uniform sampler2D spotShadowMap[ NUM_SPOT_LIGHT_SHADOWS ];
		#endif
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#if defined( SHADOWMAP_TYPE_PCF )
			uniform samplerCubeShadow pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#elif defined( SHADOWMAP_TYPE_BASIC )
			uniform samplerCube pointShadowMap[ NUM_POINT_LIGHT_SHADOWS ];
		#endif
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float interleavedGradientNoise( vec2 position ) {
			return fract( 52.9829189 * fract( dot( position, vec2( 0.06711056, 0.00583715 ) ) ) );
		}
		vec2 vogelDiskSample( int sampleIndex, int samplesCount, float phi ) {
			const float goldenAngle = 2.399963229728653;
			float r = sqrt( ( float( sampleIndex ) + 0.5 ) / float( samplesCount ) );
			float theta = float( sampleIndex ) * goldenAngle + phi;
			return vec2( cos( theta ), sin( theta ) ) * r;
		}
	#endif
	#if defined( SHADOWMAP_TYPE_PCF )
		float getShadow( sampler2DShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			shadowCoord.z += shadowBias;
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 texelSize = vec2( 1.0 ) / shadowMapSize;
				float radius = shadowRadius * texelSize.x;
				float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
				shadow = (
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 0, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 1, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 2, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 3, 5, phi ) * radius, shadowCoord.z ) ) +
					texture( shadowMap, vec3( shadowCoord.xy + vogelDiskSample( 4, 5, phi ) * radius, shadowCoord.z ) )
				) * 0.2;
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#elif defined( SHADOWMAP_TYPE_VSM )
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				vec2 distribution = texture2D( shadowMap, shadowCoord.xy ).rg;
				float mean = distribution.x;
				float variance = distribution.y * distribution.y;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					float hard_shadow = step( mean, shadowCoord.z );
				#else
					float hard_shadow = step( shadowCoord.z, mean );
				#endif
				
				if ( hard_shadow == 1.0 ) {
					shadow = 1.0;
				} else {
					variance = max( variance, 0.0000001 );
					float d = shadowCoord.z - mean;
					float p_max = variance / ( variance + d * d );
					p_max = clamp( ( p_max - 0.3 ) / 0.65, 0.0, 1.0 );
					shadow = max( hard_shadow, p_max );
				}
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#else
		float getShadow( sampler2D shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord ) {
			float shadow = 1.0;
			shadowCoord.xyz /= shadowCoord.w;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				shadowCoord.z -= shadowBias;
			#else
				shadowCoord.z += shadowBias;
			#endif
			bool inFrustum = shadowCoord.x >= 0.0 && shadowCoord.x <= 1.0 && shadowCoord.y >= 0.0 && shadowCoord.y <= 1.0;
			bool frustumTest = inFrustum && shadowCoord.z <= 1.0;
			if ( frustumTest ) {
				float depth = texture2D( shadowMap, shadowCoord.xy ).r;
				#ifdef USE_REVERSED_DEPTH_BUFFER
					shadow = step( depth, shadowCoord.z );
				#else
					shadow = step( shadowCoord.z, depth );
				#endif
			}
			return mix( 1.0, shadow, shadowIntensity );
		}
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
	#if defined( SHADOWMAP_TYPE_PCF )
	float getPointShadow( samplerCubeShadow shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 bd3D = normalize( lightToPosition );
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			#ifdef USE_REVERSED_DEPTH_BUFFER
				float dp = ( shadowCameraNear * ( shadowCameraFar - viewSpaceZ ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
				dp -= shadowBias;
			#else
				float dp = ( shadowCameraFar * ( viewSpaceZ - shadowCameraNear ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
				dp += shadowBias;
			#endif
			float texelSize = shadowRadius / shadowMapSize.x;
			vec3 absDir = abs( bd3D );
			vec3 tangent = absDir.x > absDir.z ? vec3( 0.0, 1.0, 0.0 ) : vec3( 1.0, 0.0, 0.0 );
			tangent = normalize( cross( bd3D, tangent ) );
			vec3 bitangent = cross( bd3D, tangent );
			float phi = interleavedGradientNoise( gl_FragCoord.xy ) * PI2;
			vec2 sample0 = vogelDiskSample( 0, 5, phi );
			vec2 sample1 = vogelDiskSample( 1, 5, phi );
			vec2 sample2 = vogelDiskSample( 2, 5, phi );
			vec2 sample3 = vogelDiskSample( 3, 5, phi );
			vec2 sample4 = vogelDiskSample( 4, 5, phi );
			shadow = (
				texture( shadowMap, vec4( bd3D + ( tangent * sample0.x + bitangent * sample0.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample1.x + bitangent * sample1.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample2.x + bitangent * sample2.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample3.x + bitangent * sample3.y ) * texelSize, dp ) ) +
				texture( shadowMap, vec4( bd3D + ( tangent * sample4.x + bitangent * sample4.y ) * texelSize, dp ) )
			) * 0.2;
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#elif defined( SHADOWMAP_TYPE_BASIC )
	float getPointShadow( samplerCube shadowMap, vec2 shadowMapSize, float shadowIntensity, float shadowBias, float shadowRadius, vec4 shadowCoord, float shadowCameraNear, float shadowCameraFar ) {
		float shadow = 1.0;
		vec3 lightToPosition = shadowCoord.xyz;
		vec3 absVec = abs( lightToPosition );
		float viewSpaceZ = max( max( absVec.x, absVec.y ), absVec.z );
		if ( viewSpaceZ - shadowCameraFar <= 0.0 && viewSpaceZ - shadowCameraNear >= 0.0 ) {
			float dp = ( shadowCameraFar * ( viewSpaceZ - shadowCameraNear ) ) / ( viewSpaceZ * ( shadowCameraFar - shadowCameraNear ) );
			dp += shadowBias;
			vec3 bd3D = normalize( lightToPosition );
			float depth = textureCube( shadowMap, bd3D ).r;
			#ifdef USE_REVERSED_DEPTH_BUFFER
				depth = 1.0 - depth;
			#endif
			shadow = step( dp, depth );
		}
		return mix( 1.0, shadow, shadowIntensity );
	}
	#endif
	#endif
#endif`,Wb=`#if NUM_SPOT_LIGHT_COORDS > 0
	uniform mat4 spotLightMatrix[ NUM_SPOT_LIGHT_COORDS ];
	varying vec4 vSpotLightCoord[ NUM_SPOT_LIGHT_COORDS ];
#endif
#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
		uniform mat4 directionalShadowMatrix[ NUM_DIR_LIGHT_SHADOWS ];
		varying vec4 vDirectionalShadowCoord[ NUM_DIR_LIGHT_SHADOWS ];
		struct DirectionalLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform DirectionalLightShadow directionalLightShadows[ NUM_DIR_LIGHT_SHADOWS ];
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
		struct SpotLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
		};
		uniform SpotLightShadow spotLightShadows[ NUM_SPOT_LIGHT_SHADOWS ];
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		uniform mat4 pointShadowMatrix[ NUM_POINT_LIGHT_SHADOWS ];
		varying vec4 vPointShadowCoord[ NUM_POINT_LIGHT_SHADOWS ];
		struct PointLightShadow {
			float shadowIntensity;
			float shadowBias;
			float shadowNormalBias;
			float shadowRadius;
			vec2 shadowMapSize;
			float shadowCameraNear;
			float shadowCameraFar;
		};
		uniform PointLightShadow pointLightShadows[ NUM_POINT_LIGHT_SHADOWS ];
	#endif
#endif`,$b=`#if ( defined( USE_SHADOWMAP ) && ( NUM_DIR_LIGHT_SHADOWS > 0 || NUM_POINT_LIGHT_SHADOWS > 0 ) ) || ( NUM_SPOT_LIGHT_COORDS > 0 )
	#ifdef HAS_NORMAL
		vec3 shadowWorldNormal = inverseTransformDirection( transformedNormal, viewMatrix );
	#else
		vec3 shadowWorldNormal = vec3( 0.0 );
	#endif
	vec4 shadowWorldPosition;
#endif
#if defined( USE_SHADOWMAP )
	#if NUM_DIR_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * directionalLightShadows[ i ].shadowNormalBias, 0 );
			vDirectionalShadowCoord[ i ] = directionalShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0
		#pragma unroll_loop_start
		for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
			shadowWorldPosition = worldPosition + vec4( shadowWorldNormal * pointLightShadows[ i ].shadowNormalBias, 0 );
			vPointShadowCoord[ i ] = pointShadowMatrix[ i ] * shadowWorldPosition;
		}
		#pragma unroll_loop_end
	#endif
#endif
#if NUM_SPOT_LIGHT_COORDS > 0
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_COORDS; i ++ ) {
		shadowWorldPosition = worldPosition;
		#if ( defined( USE_SHADOWMAP ) && UNROLLED_LOOP_INDEX < NUM_SPOT_LIGHT_SHADOWS )
			shadowWorldPosition.xyz += shadowWorldNormal * spotLightShadows[ i ].shadowNormalBias;
		#endif
		vSpotLightCoord[ i ] = spotLightMatrix[ i ] * shadowWorldPosition;
	}
	#pragma unroll_loop_end
#endif`,Xb=`float getShadowMask() {
	float shadow = 1.0;
	#ifdef USE_SHADOWMAP
	#if NUM_DIR_LIGHT_SHADOWS > 0
	DirectionalLightShadow directionalLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_DIR_LIGHT_SHADOWS; i ++ ) {
		directionalLight = directionalLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( directionalShadowMap[ i ], directionalLight.shadowMapSize, directionalLight.shadowIntensity, directionalLight.shadowBias, directionalLight.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_SPOT_LIGHT_SHADOWS > 0
	SpotLightShadow spotLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_SPOT_LIGHT_SHADOWS; i ++ ) {
		spotLight = spotLightShadows[ i ];
		shadow *= receiveShadow ? getShadow( spotShadowMap[ i ], spotLight.shadowMapSize, spotLight.shadowIntensity, spotLight.shadowBias, spotLight.shadowRadius, vSpotLightCoord[ i ] ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#if NUM_POINT_LIGHT_SHADOWS > 0 && ( defined( SHADOWMAP_TYPE_PCF ) || defined( SHADOWMAP_TYPE_BASIC ) )
	PointLightShadow pointLight;
	#pragma unroll_loop_start
	for ( int i = 0; i < NUM_POINT_LIGHT_SHADOWS; i ++ ) {
		pointLight = pointLightShadows[ i ];
		shadow *= receiveShadow ? getPointShadow( pointShadowMap[ i ], pointLight.shadowMapSize, pointLight.shadowIntensity, pointLight.shadowBias, pointLight.shadowRadius, vPointShadowCoord[ i ], pointLight.shadowCameraNear, pointLight.shadowCameraFar ) : 1.0;
	}
	#pragma unroll_loop_end
	#endif
	#endif
	return shadow;
}`,qb=`#ifdef USE_SKINNING
	mat4 boneMatX = getBoneMatrix( skinIndex.x );
	mat4 boneMatY = getBoneMatrix( skinIndex.y );
	mat4 boneMatZ = getBoneMatrix( skinIndex.z );
	mat4 boneMatW = getBoneMatrix( skinIndex.w );
#endif`,Yb=`#ifdef USE_SKINNING
	uniform mat4 bindMatrix;
	uniform mat4 bindMatrixInverse;
	uniform highp sampler2D boneTexture;
	mat4 getBoneMatrix( const in float i ) {
		int size = textureSize( boneTexture, 0 ).x;
		int j = int( i ) * 4;
		int x = j % size;
		int y = j / size;
		vec4 v1 = texelFetch( boneTexture, ivec2( x, y ), 0 );
		vec4 v2 = texelFetch( boneTexture, ivec2( x + 1, y ), 0 );
		vec4 v3 = texelFetch( boneTexture, ivec2( x + 2, y ), 0 );
		vec4 v4 = texelFetch( boneTexture, ivec2( x + 3, y ), 0 );
		return mat4( v1, v2, v3, v4 );
	}
#endif`,jb=`#ifdef USE_SKINNING
	vec4 skinVertex = bindMatrix * vec4( transformed, 1.0 );
	vec4 skinned = vec4( 0.0 );
	skinned += boneMatX * skinVertex * skinWeight.x;
	skinned += boneMatY * skinVertex * skinWeight.y;
	skinned += boneMatZ * skinVertex * skinWeight.z;
	skinned += boneMatW * skinVertex * skinWeight.w;
	transformed = ( bindMatrixInverse * skinned ).xyz;
#endif`,Kb=`#ifdef USE_SKINNING
	mat4 skinMatrix = mat4( 0.0 );
	skinMatrix += skinWeight.x * boneMatX;
	skinMatrix += skinWeight.y * boneMatY;
	skinMatrix += skinWeight.z * boneMatZ;
	skinMatrix += skinWeight.w * boneMatW;
	skinMatrix = bindMatrixInverse * skinMatrix * bindMatrix;
	objectNormal = vec4( skinMatrix * vec4( objectNormal, 0.0 ) ).xyz;
	#ifdef USE_TANGENT
		objectTangent = vec4( skinMatrix * vec4( objectTangent, 0.0 ) ).xyz;
	#endif
#endif`,Zb=`float specularStrength;
#ifdef USE_SPECULARMAP
	vec4 texelSpecular = texture2D( specularMap, vSpecularMapUv );
	specularStrength = texelSpecular.r;
#else
	specularStrength = 1.0;
#endif`,Jb=`#ifdef USE_SPECULARMAP
	uniform sampler2D specularMap;
#endif`,Qb=`#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#endif`,e1=`#ifndef saturate
#define saturate( a ) clamp( a, 0.0, 1.0 )
#endif
uniform float toneMappingExposure;
vec3 LinearToneMapping( vec3 color ) {
	return saturate( toneMappingExposure * color );
}
vec3 ReinhardToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	return saturate( color / ( vec3( 1.0 ) + color ) );
}
vec3 CineonToneMapping( vec3 color ) {
	color *= toneMappingExposure;
	color = max( vec3( 0.0 ), color - 0.004 );
	return pow( ( color * ( 6.2 * color + 0.5 ) ) / ( color * ( 6.2 * color + 1.7 ) + 0.06 ), vec3( 2.2 ) );
}
vec3 RRTAndODTFit( vec3 v ) {
	vec3 a = v * ( v + 0.0245786 ) - 0.000090537;
	vec3 b = v * ( 0.983729 * v + 0.4329510 ) + 0.238081;
	return a / b;
}
vec3 ACESFilmicToneMapping( vec3 color ) {
	const mat3 ACESInputMat = mat3(
		vec3( 0.59719, 0.07600, 0.02840 ),		vec3( 0.35458, 0.90834, 0.13383 ),
		vec3( 0.04823, 0.01566, 0.83777 )
	);
	const mat3 ACESOutputMat = mat3(
		vec3(  1.60475, -0.10208, -0.00327 ),		vec3( -0.53108,  1.10813, -0.07276 ),
		vec3( -0.07367, -0.00605,  1.07602 )
	);
	color *= toneMappingExposure / 0.6;
	color = ACESInputMat * color;
	color = RRTAndODTFit( color );
	color = ACESOutputMat * color;
	return saturate( color );
}
const mat3 LINEAR_REC2020_TO_LINEAR_SRGB = mat3(
	vec3( 1.6605, - 0.1246, - 0.0182 ),
	vec3( - 0.5876, 1.1329, - 0.1006 ),
	vec3( - 0.0728, - 0.0083, 1.1187 )
);
const mat3 LINEAR_SRGB_TO_LINEAR_REC2020 = mat3(
	vec3( 0.6274, 0.0691, 0.0164 ),
	vec3( 0.3293, 0.9195, 0.0880 ),
	vec3( 0.0433, 0.0113, 0.8956 )
);
vec3 agxDefaultContrastApprox( vec3 x ) {
	vec3 x2 = x * x;
	vec3 x4 = x2 * x2;
	return + 15.5 * x4 * x2
		- 40.14 * x4 * x
		+ 31.96 * x4
		- 6.868 * x2 * x
		+ 0.4298 * x2
		+ 0.1191 * x
		- 0.00232;
}
vec3 AgXToneMapping( vec3 color ) {
	const mat3 AgXInsetMatrix = mat3(
		vec3( 0.856627153315983, 0.137318972929847, 0.11189821299995 ),
		vec3( 0.0951212405381588, 0.761241990602591, 0.0767994186031903 ),
		vec3( 0.0482516061458583, 0.101439036467562, 0.811302368396859 )
	);
	const mat3 AgXOutsetMatrix = mat3(
		vec3( 1.1271005818144368, - 0.1413297634984383, - 0.14132976349843826 ),
		vec3( - 0.11060664309660323, 1.157823702216272, - 0.11060664309660294 ),
		vec3( - 0.016493938717834573, - 0.016493938717834257, 1.2519364065950405 )
	);
	const float AgxMinEv = - 12.47393;	const float AgxMaxEv = 4.026069;
	color *= toneMappingExposure;
	color = LINEAR_SRGB_TO_LINEAR_REC2020 * color;
	color = AgXInsetMatrix * color;
	color = max( color, 1e-10 );	color = log2( color );
	color = ( color - AgxMinEv ) / ( AgxMaxEv - AgxMinEv );
	color = clamp( color, 0.0, 1.0 );
	color = agxDefaultContrastApprox( color );
	color = AgXOutsetMatrix * color;
	color = pow( max( vec3( 0.0 ), color ), vec3( 2.2 ) );
	color = LINEAR_REC2020_TO_LINEAR_SRGB * color;
	color = clamp( color, 0.0, 1.0 );
	return color;
}
vec3 NeutralToneMapping( vec3 color ) {
	const float StartCompression = 0.8 - 0.04;
	const float Desaturation = 0.15;
	color *= toneMappingExposure;
	float x = min( color.r, min( color.g, color.b ) );
	float offset = x < 0.08 ? x - 6.25 * x * x : 0.04;
	color -= offset;
	float peak = max( color.r, max( color.g, color.b ) );
	if ( peak < StartCompression ) return color;
	float d = 1. - StartCompression;
	float newPeak = 1. - d * d / ( peak + d - StartCompression );
	color *= newPeak / peak;
	float g = 1. - 1. / ( Desaturation * ( peak - newPeak ) + 1. );
	return mix( color, vec3( newPeak ), g );
}
vec3 CustomToneMapping( vec3 color ) { return color; }`,t1=`#ifdef USE_TRANSMISSION
	material.transmission = transmission;
	material.transmissionAlpha = 1.0;
	material.thickness = thickness;
	material.attenuationDistance = attenuationDistance;
	material.attenuationColor = attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		material.transmission *= texture2D( transmissionMap, vTransmissionMapUv ).r;
	#endif
	#ifdef USE_THICKNESSMAP
		material.thickness *= texture2D( thicknessMap, vThicknessMapUv ).g;
	#endif
	vec3 pos = vWorldPosition;
	vec3 v = normalize( cameraPosition - pos );
	vec3 n = inverseTransformDirection( normal, viewMatrix );
	vec4 transmitted = getIBLVolumeRefraction(
		n, v, material.roughness, material.diffuseContribution, material.specularColorBlended, material.specularF90,
		pos, modelMatrix, viewMatrix, projectionMatrix, material.dispersion, material.ior, material.thickness,
		material.attenuationColor, material.attenuationDistance );
	material.transmissionAlpha = mix( material.transmissionAlpha, transmitted.a, material.transmission );
	totalDiffuse = mix( totalDiffuse, transmitted.rgb, material.transmission );
#endif`,n1=`#ifdef USE_TRANSMISSION
	uniform float transmission;
	uniform float thickness;
	uniform float attenuationDistance;
	uniform vec3 attenuationColor;
	#ifdef USE_TRANSMISSIONMAP
		uniform sampler2D transmissionMap;
	#endif
	#ifdef USE_THICKNESSMAP
		uniform sampler2D thicknessMap;
	#endif
	uniform vec2 transmissionSamplerSize;
	uniform sampler2D transmissionSamplerMap;
	uniform mat4 modelMatrix;
	uniform mat4 projectionMatrix;
	varying vec3 vWorldPosition;
	float w0( float a ) {
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - a + 3.0 ) - 3.0 ) + 1.0 );
	}
	float w1( float a ) {
		return ( 1.0 / 6.0 ) * ( a *  a * ( 3.0 * a - 6.0 ) + 4.0 );
	}
	float w2( float a ){
		return ( 1.0 / 6.0 ) * ( a * ( a * ( - 3.0 * a + 3.0 ) + 3.0 ) + 1.0 );
	}
	float w3( float a ) {
		return ( 1.0 / 6.0 ) * ( a * a * a );
	}
	float g0( float a ) {
		return w0( a ) + w1( a );
	}
	float g1( float a ) {
		return w2( a ) + w3( a );
	}
	float h0( float a ) {
		return - 1.0 + w1( a ) / ( w0( a ) + w1( a ) );
	}
	float h1( float a ) {
		return 1.0 + w3( a ) / ( w2( a ) + w3( a ) );
	}
	vec4 bicubic( sampler2D tex, vec2 uv, vec4 texelSize, float lod ) {
		uv = uv * texelSize.zw + 0.5;
		vec2 iuv = floor( uv );
		vec2 fuv = fract( uv );
		float g0x = g0( fuv.x );
		float g1x = g1( fuv.x );
		float h0x = h0( fuv.x );
		float h1x = h1( fuv.x );
		float h0y = h0( fuv.y );
		float h1y = h1( fuv.y );
		vec2 p0 = ( vec2( iuv.x + h0x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p1 = ( vec2( iuv.x + h1x, iuv.y + h0y ) - 0.5 ) * texelSize.xy;
		vec2 p2 = ( vec2( iuv.x + h0x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		vec2 p3 = ( vec2( iuv.x + h1x, iuv.y + h1y ) - 0.5 ) * texelSize.xy;
		return g0( fuv.y ) * ( g0x * textureLod( tex, p0, lod ) + g1x * textureLod( tex, p1, lod ) ) +
			g1( fuv.y ) * ( g0x * textureLod( tex, p2, lod ) + g1x * textureLod( tex, p3, lod ) );
	}
	vec4 textureBicubic( sampler2D sampler, vec2 uv, float lod ) {
		vec2 fLodSize = vec2( textureSize( sampler, int( lod ) ) );
		vec2 cLodSize = vec2( textureSize( sampler, int( lod + 1.0 ) ) );
		vec2 fLodSizeInv = 1.0 / fLodSize;
		vec2 cLodSizeInv = 1.0 / cLodSize;
		vec4 fSample = bicubic( sampler, uv, vec4( fLodSizeInv, fLodSize ), floor( lod ) );
		vec4 cSample = bicubic( sampler, uv, vec4( cLodSizeInv, cLodSize ), ceil( lod ) );
		return mix( fSample, cSample, fract( lod ) );
	}
	vec3 getVolumeTransmissionRay( const in vec3 n, const in vec3 v, const in float thickness, const in float ior, const in mat4 modelMatrix ) {
		vec3 refractionVector = refract( - v, normalize( n ), 1.0 / ior );
		vec3 modelScale;
		modelScale.x = length( vec3( modelMatrix[ 0 ].xyz ) );
		modelScale.y = length( vec3( modelMatrix[ 1 ].xyz ) );
		modelScale.z = length( vec3( modelMatrix[ 2 ].xyz ) );
		return normalize( refractionVector ) * thickness * modelScale;
	}
	float applyIorToRoughness( const in float roughness, const in float ior ) {
		return roughness * clamp( ior * 2.0 - 2.0, 0.0, 1.0 );
	}
	vec4 getTransmissionSample( const in vec2 fragCoord, const in float roughness, const in float ior ) {
		float lod = log2( transmissionSamplerSize.x ) * applyIorToRoughness( roughness, ior );
		return textureBicubic( transmissionSamplerMap, fragCoord.xy, lod );
	}
	vec3 volumeAttenuation( const in float transmissionDistance, const in vec3 attenuationColor, const in float attenuationDistance ) {
		if ( isinf( attenuationDistance ) ) {
			return vec3( 1.0 );
		} else {
			vec3 attenuationCoefficient = -log( attenuationColor ) / attenuationDistance;
			vec3 transmittance = exp( - attenuationCoefficient * transmissionDistance );			return transmittance;
		}
	}
	vec4 getIBLVolumeRefraction( const in vec3 n, const in vec3 v, const in float roughness, const in vec3 diffuseColor,
		const in vec3 specularColor, const in float specularF90, const in vec3 position, const in mat4 modelMatrix,
		const in mat4 viewMatrix, const in mat4 projMatrix, const in float dispersion, const in float ior, const in float thickness,
		const in vec3 attenuationColor, const in float attenuationDistance ) {
		vec4 transmittedLight;
		vec3 transmittance;
		#ifdef USE_DISPERSION
			float halfSpread = ( ior - 1.0 ) * 0.025 * dispersion;
			vec3 iors = vec3( ior - halfSpread, ior, ior + halfSpread );
			for ( int i = 0; i < 3; i ++ ) {
				vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, iors[ i ], modelMatrix );
				vec3 refractedRayExit = position + transmissionRay;
				vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
				vec2 refractionCoords = ndcPos.xy / ndcPos.w;
				refractionCoords += 1.0;
				refractionCoords /= 2.0;
				vec4 transmissionSample = getTransmissionSample( refractionCoords, roughness, iors[ i ] );
				transmittedLight[ i ] = transmissionSample[ i ];
				transmittedLight.a += transmissionSample.a;
				transmittance[ i ] = diffuseColor[ i ] * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance )[ i ];
			}
			transmittedLight.a /= 3.0;
		#else
			vec3 transmissionRay = getVolumeTransmissionRay( n, v, thickness, ior, modelMatrix );
			vec3 refractedRayExit = position + transmissionRay;
			vec4 ndcPos = projMatrix * viewMatrix * vec4( refractedRayExit, 1.0 );
			vec2 refractionCoords = ndcPos.xy / ndcPos.w;
			refractionCoords += 1.0;
			refractionCoords /= 2.0;
			transmittedLight = getTransmissionSample( refractionCoords, roughness, ior );
			transmittance = diffuseColor * volumeAttenuation( length( transmissionRay ), attenuationColor, attenuationDistance );
		#endif
		vec3 attenuatedColor = transmittance * transmittedLight.rgb;
		vec3 F = EnvironmentBRDF( n, v, specularColor, specularF90, roughness );
		float transmittanceFactor = ( transmittance.r + transmittance.g + transmittance.b ) / 3.0;
		return vec4( ( 1.0 - F ) * attenuatedColor, 1.0 - ( 1.0 - transmittedLight.a ) * transmittanceFactor );
	}
#endif`,i1=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_SPECULARMAP
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,s1=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	varying vec2 vUv;
#endif
#ifdef USE_MAP
	uniform mat3 mapTransform;
	varying vec2 vMapUv;
#endif
#ifdef USE_ALPHAMAP
	uniform mat3 alphaMapTransform;
	varying vec2 vAlphaMapUv;
#endif
#ifdef USE_LIGHTMAP
	uniform mat3 lightMapTransform;
	varying vec2 vLightMapUv;
#endif
#ifdef USE_AOMAP
	uniform mat3 aoMapTransform;
	varying vec2 vAoMapUv;
#endif
#ifdef USE_BUMPMAP
	uniform mat3 bumpMapTransform;
	varying vec2 vBumpMapUv;
#endif
#ifdef USE_NORMALMAP
	uniform mat3 normalMapTransform;
	varying vec2 vNormalMapUv;
#endif
#ifdef USE_DISPLACEMENTMAP
	uniform mat3 displacementMapTransform;
	varying vec2 vDisplacementMapUv;
#endif
#ifdef USE_EMISSIVEMAP
	uniform mat3 emissiveMapTransform;
	varying vec2 vEmissiveMapUv;
#endif
#ifdef USE_METALNESSMAP
	uniform mat3 metalnessMapTransform;
	varying vec2 vMetalnessMapUv;
#endif
#ifdef USE_ROUGHNESSMAP
	uniform mat3 roughnessMapTransform;
	varying vec2 vRoughnessMapUv;
#endif
#ifdef USE_ANISOTROPYMAP
	uniform mat3 anisotropyMapTransform;
	varying vec2 vAnisotropyMapUv;
#endif
#ifdef USE_CLEARCOATMAP
	uniform mat3 clearcoatMapTransform;
	varying vec2 vClearcoatMapUv;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	uniform mat3 clearcoatNormalMapTransform;
	varying vec2 vClearcoatNormalMapUv;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	uniform mat3 clearcoatRoughnessMapTransform;
	varying vec2 vClearcoatRoughnessMapUv;
#endif
#ifdef USE_SHEEN_COLORMAP
	uniform mat3 sheenColorMapTransform;
	varying vec2 vSheenColorMapUv;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	uniform mat3 sheenRoughnessMapTransform;
	varying vec2 vSheenRoughnessMapUv;
#endif
#ifdef USE_IRIDESCENCEMAP
	uniform mat3 iridescenceMapTransform;
	varying vec2 vIridescenceMapUv;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	uniform mat3 iridescenceThicknessMapTransform;
	varying vec2 vIridescenceThicknessMapUv;
#endif
#ifdef USE_SPECULARMAP
	uniform mat3 specularMapTransform;
	varying vec2 vSpecularMapUv;
#endif
#ifdef USE_SPECULAR_COLORMAP
	uniform mat3 specularColorMapTransform;
	varying vec2 vSpecularColorMapUv;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	uniform mat3 specularIntensityMapTransform;
	varying vec2 vSpecularIntensityMapUv;
#endif
#ifdef USE_TRANSMISSIONMAP
	uniform mat3 transmissionMapTransform;
	varying vec2 vTransmissionMapUv;
#endif
#ifdef USE_THICKNESSMAP
	uniform mat3 thicknessMapTransform;
	varying vec2 vThicknessMapUv;
#endif`,r1=`#if defined( USE_UV ) || defined( USE_ANISOTROPY )
	vUv = vec3( uv, 1 ).xy;
#endif
#ifdef USE_MAP
	vMapUv = ( mapTransform * vec3( MAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ALPHAMAP
	vAlphaMapUv = ( alphaMapTransform * vec3( ALPHAMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_LIGHTMAP
	vLightMapUv = ( lightMapTransform * vec3( LIGHTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_AOMAP
	vAoMapUv = ( aoMapTransform * vec3( AOMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_BUMPMAP
	vBumpMapUv = ( bumpMapTransform * vec3( BUMPMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_NORMALMAP
	vNormalMapUv = ( normalMapTransform * vec3( NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_DISPLACEMENTMAP
	vDisplacementMapUv = ( displacementMapTransform * vec3( DISPLACEMENTMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_EMISSIVEMAP
	vEmissiveMapUv = ( emissiveMapTransform * vec3( EMISSIVEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_METALNESSMAP
	vMetalnessMapUv = ( metalnessMapTransform * vec3( METALNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ROUGHNESSMAP
	vRoughnessMapUv = ( roughnessMapTransform * vec3( ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_ANISOTROPYMAP
	vAnisotropyMapUv = ( anisotropyMapTransform * vec3( ANISOTROPYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOATMAP
	vClearcoatMapUv = ( clearcoatMapTransform * vec3( CLEARCOATMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_NORMALMAP
	vClearcoatNormalMapUv = ( clearcoatNormalMapTransform * vec3( CLEARCOAT_NORMALMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_CLEARCOAT_ROUGHNESSMAP
	vClearcoatRoughnessMapUv = ( clearcoatRoughnessMapTransform * vec3( CLEARCOAT_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCEMAP
	vIridescenceMapUv = ( iridescenceMapTransform * vec3( IRIDESCENCEMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_IRIDESCENCE_THICKNESSMAP
	vIridescenceThicknessMapUv = ( iridescenceThicknessMapTransform * vec3( IRIDESCENCE_THICKNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_COLORMAP
	vSheenColorMapUv = ( sheenColorMapTransform * vec3( SHEEN_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SHEEN_ROUGHNESSMAP
	vSheenRoughnessMapUv = ( sheenRoughnessMapTransform * vec3( SHEEN_ROUGHNESSMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULARMAP
	vSpecularMapUv = ( specularMapTransform * vec3( SPECULARMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_COLORMAP
	vSpecularColorMapUv = ( specularColorMapTransform * vec3( SPECULAR_COLORMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_SPECULAR_INTENSITYMAP
	vSpecularIntensityMapUv = ( specularIntensityMapTransform * vec3( SPECULAR_INTENSITYMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_TRANSMISSIONMAP
	vTransmissionMapUv = ( transmissionMapTransform * vec3( TRANSMISSIONMAP_UV, 1 ) ).xy;
#endif
#ifdef USE_THICKNESSMAP
	vThicknessMapUv = ( thicknessMapTransform * vec3( THICKNESSMAP_UV, 1 ) ).xy;
#endif`,o1=`#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
	vec4 worldPosition = vec4( transformed, 1.0 );
	#ifdef USE_BATCHING
		worldPosition = batchingMatrix * worldPosition;
	#endif
	#ifdef USE_INSTANCING
		worldPosition = instanceMatrix * worldPosition;
	#endif
	worldPosition = modelMatrix * worldPosition;
#endif`;const a1=`varying vec2 vUv;
uniform mat3 uvTransform;
void main() {
	vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	gl_Position = vec4( position.xy, 1.0, 1.0 );
}`,l1=`uniform sampler2D t2D;
uniform float backgroundIntensity;
varying vec2 vUv;
void main() {
	vec4 texColor = texture2D( t2D, vUv );
	#ifdef DECODE_VIDEO_TEXTURE
		texColor = vec4( mix( pow( texColor.rgb * 0.9478672986 + vec3( 0.0521327014 ), vec3( 2.4 ) ), texColor.rgb * 0.0773993808, vec3( lessThanEqual( texColor.rgb, vec3( 0.04045 ) ) ) ), texColor.w );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,c1=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,u1=`#ifdef ENVMAP_TYPE_CUBE
	uniform samplerCube envMap;
#elif defined( ENVMAP_TYPE_CUBE_UV )
	uniform sampler2D envMap;
#endif
uniform float backgroundBlurriness;
uniform float backgroundIntensity;
uniform mat3 backgroundRotation;
varying vec3 vWorldDirection;
#include <cube_uv_reflection_fragment>
void main() {
	#ifdef ENVMAP_TYPE_CUBE
		vec4 texColor = textureCube( envMap, backgroundRotation * vWorldDirection );
	#elif defined( ENVMAP_TYPE_CUBE_UV )
		vec4 texColor = textureCubeUV( envMap, backgroundRotation * vWorldDirection, backgroundBlurriness );
	#else
		vec4 texColor = vec4( 0.0, 0.0, 0.0, 1.0 );
	#endif
	texColor.rgb *= backgroundIntensity;
	gl_FragColor = texColor;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,d1=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
	gl_Position.z = gl_Position.w;
}`,f1=`uniform samplerCube tCube;
uniform float tFlip;
uniform float opacity;
varying vec3 vWorldDirection;
void main() {
	vec4 texColor = textureCube( tCube, vec3( tFlip * vWorldDirection.x, vWorldDirection.yz ) );
	gl_FragColor = texColor;
	gl_FragColor.a *= opacity;
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,h1=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
varying vec2 vHighPrecisionZW;
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vHighPrecisionZW = gl_Position.zw;
}`,p1=`#if DEPTH_PACKING == 3200
	uniform float opacity;
#endif
#include <common>
#include <packing>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
varying vec2 vHighPrecisionZW;
void main() {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#if DEPTH_PACKING == 3200
		diffuseColor.a = opacity;
	#endif
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <logdepthbuf_fragment>
	#ifdef USE_REVERSED_DEPTH_BUFFER
		float fragCoordZ = vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ];
	#else
		float fragCoordZ = 0.5 * vHighPrecisionZW[ 0 ] / vHighPrecisionZW[ 1 ] + 0.5;
	#endif
	#if DEPTH_PACKING == 3200
		gl_FragColor = vec4( vec3( 1.0 - fragCoordZ ), opacity );
	#elif DEPTH_PACKING == 3201
		gl_FragColor = packDepthToRGBA( fragCoordZ );
	#elif DEPTH_PACKING == 3202
		gl_FragColor = vec4( packDepthToRGB( fragCoordZ ), 1.0 );
	#elif DEPTH_PACKING == 3203
		gl_FragColor = vec4( packDepthToRG( fragCoordZ ), 0.0, 1.0 );
	#endif
}`,m1=`#define DISTANCE
varying vec3 vWorldPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <skinbase_vertex>
	#include <morphinstance_vertex>
	#ifdef USE_DISPLACEMENTMAP
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <worldpos_vertex>
	#include <clipping_planes_vertex>
	vWorldPosition = worldPosition.xyz;
}`,g1=`#define DISTANCE
uniform vec3 referencePosition;
uniform float nearDistance;
uniform float farDistance;
varying vec3 vWorldPosition;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <clipping_planes_pars_fragment>
void main () {
	vec4 diffuseColor = vec4( 1.0 );
	#include <clipping_planes_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	float dist = length( vWorldPosition - referencePosition );
	dist = ( dist - nearDistance ) / ( farDistance - nearDistance );
	dist = saturate( dist );
	gl_FragColor = vec4( dist, 0.0, 0.0, 1.0 );
}`,_1=`varying vec3 vWorldDirection;
#include <common>
void main() {
	vWorldDirection = transformDirection( position, modelMatrix );
	#include <begin_vertex>
	#include <project_vertex>
}`,v1=`uniform sampler2D tEquirect;
varying vec3 vWorldDirection;
#include <common>
void main() {
	vec3 direction = normalize( vWorldDirection );
	vec2 sampleUV = equirectUv( direction );
	gl_FragColor = texture2D( tEquirect, sampleUV );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
}`,x1=`uniform float scale;
attribute float lineDistance;
varying float vLineDistance;
#include <common>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	vLineDistance = scale * lineDistance;
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,S1=`uniform vec3 diffuse;
uniform float opacity;
uniform float dashSize;
uniform float totalSize;
varying float vLineDistance;
#include <common>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	if ( mod( vLineDistance, totalSize ) > dashSize ) {
		discard;
	}
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,M1=`#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#if defined ( USE_ENVMAP ) || defined ( USE_SKINNING )
		#include <beginnormal_vertex>
		#include <morphnormal_vertex>
		#include <skinbase_vertex>
		#include <skinnormal_vertex>
		#include <defaultnormal_vertex>
	#endif
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <fog_vertex>
}`,y1=`uniform vec3 diffuse;
uniform float opacity;
#ifndef FLAT_SHADED
	varying vec3 vNormal;
#endif
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <fog_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	#ifdef USE_LIGHTMAP
		vec4 lightMapTexel = texture2D( lightMap, vLightMapUv );
		reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;
	#else
		reflectedLight.indirectDiffuse += vec3( 1.0 );
	#endif
	#include <aomap_fragment>
	reflectedLight.indirectDiffuse *= diffuseColor.rgb;
	vec3 outgoingLight = reflectedLight.indirectDiffuse;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,b1=`#define LAMBERT
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,E1=`#define LAMBERT
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_lambert_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_lambert_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,T1=`#define MATCAP
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <color_pars_vertex>
#include <displacementmap_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
	vViewPosition = - mvPosition.xyz;
}`,A1=`#define MATCAP
uniform vec3 diffuse;
uniform float opacity;
uniform sampler2D matcap;
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	vec3 viewDir = normalize( vViewPosition );
	vec3 x = normalize( vec3( viewDir.z, 0.0, - viewDir.x ) );
	vec3 y = cross( viewDir, x );
	vec2 uv = vec2( dot( x, normal ), dot( y, normal ) ) * 0.495 + 0.5;
	#ifdef USE_MATCAP
		vec4 matcapColor = texture2D( matcap, uv );
	#else
		vec4 matcapColor = vec4( vec3( mix( 0.2, 0.8, uv.y ) ), 1.0 );
	#endif
	vec3 outgoingLight = diffuseColor.rgb * matcapColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,w1=`#define NORMAL
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	vViewPosition = - mvPosition.xyz;
#endif
}`,C1=`#define NORMAL
uniform float opacity;
#if defined( FLAT_SHADED ) || defined( USE_BUMPMAP ) || defined( USE_NORMALMAP_TANGENTSPACE )
	varying vec3 vViewPosition;
#endif
#include <uv_pars_fragment>
#include <normal_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( 0.0, 0.0, 0.0, opacity );
	#include <clipping_planes_fragment>
	#include <logdepthbuf_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	gl_FragColor = vec4( normalize( normal ) * 0.5 + 0.5, diffuseColor.a );
	#ifdef OPAQUE
		gl_FragColor.a = 1.0;
	#endif
}`,R1=`#define PHONG
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <envmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <envmap_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,P1=`#define PHONG
uniform vec3 diffuse;
uniform vec3 emissive;
uniform vec3 specular;
uniform float shininess;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_phong_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <specularmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <specularmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_phong_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;
	#include <envmap_fragment>
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,I1=`#define STANDARD
varying vec3 vViewPosition;
#ifdef USE_TRANSMISSION
	varying vec3 vWorldPosition;
#endif
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
#ifdef USE_TRANSMISSION
	vWorldPosition = worldPosition.xyz;
#endif
}`,L1=`#define STANDARD
#ifdef PHYSICAL
	#define IOR
	#define USE_SPECULAR
#endif
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float roughness;
uniform float metalness;
uniform float opacity;
#ifdef IOR
	uniform float ior;
#endif
#ifdef USE_SPECULAR
	uniform float specularIntensity;
	uniform vec3 specularColor;
	#ifdef USE_SPECULAR_COLORMAP
		uniform sampler2D specularColorMap;
	#endif
	#ifdef USE_SPECULAR_INTENSITYMAP
		uniform sampler2D specularIntensityMap;
	#endif
#endif
#ifdef USE_CLEARCOAT
	uniform float clearcoat;
	uniform float clearcoatRoughness;
#endif
#ifdef USE_DISPERSION
	uniform float dispersion;
#endif
#ifdef USE_IRIDESCENCE
	uniform float iridescence;
	uniform float iridescenceIOR;
	uniform float iridescenceThicknessMinimum;
	uniform float iridescenceThicknessMaximum;
#endif
#ifdef USE_SHEEN
	uniform vec3 sheenColor;
	uniform float sheenRoughness;
	#ifdef USE_SHEEN_COLORMAP
		uniform sampler2D sheenColorMap;
	#endif
	#ifdef USE_SHEEN_ROUGHNESSMAP
		uniform sampler2D sheenRoughnessMap;
	#endif
#endif
#ifdef USE_ANISOTROPY
	uniform vec2 anisotropyVector;
	#ifdef USE_ANISOTROPYMAP
		uniform sampler2D anisotropyMap;
	#endif
#endif
varying vec3 vViewPosition;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <iridescence_fragment>
#include <cube_uv_reflection_fragment>
#include <envmap_common_pars_fragment>
#include <envmap_physical_pars_fragment>
#include <fog_pars_fragment>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_physical_pars_fragment>
#include <transmission_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <clearcoat_pars_fragment>
#include <iridescence_pars_fragment>
#include <roughnessmap_pars_fragment>
#include <metalnessmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <roughnessmap_fragment>
	#include <metalnessmap_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <clearcoat_normal_fragment_begin>
	#include <clearcoat_normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_physical_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 totalDiffuse = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
	vec3 totalSpecular = reflectedLight.directSpecular + reflectedLight.indirectSpecular;
	#include <transmission_fragment>
	vec3 outgoingLight = totalDiffuse + totalSpecular + totalEmissiveRadiance;
	#ifdef USE_SHEEN
 
		outgoingLight = outgoingLight + sheenSpecularDirect + sheenSpecularIndirect;
 
 	#endif
	#ifdef USE_CLEARCOAT
		float dotNVcc = saturate( dot( geometryClearcoatNormal, geometryViewDir ) );
		vec3 Fcc = F_Schlick( material.clearcoatF0, material.clearcoatF90, dotNVcc );
		outgoingLight = outgoingLight * ( 1.0 - material.clearcoat * Fcc ) + ( clearcoatSpecularDirect + clearcoatSpecularIndirect ) * material.clearcoat;
	#endif
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,D1=`#define TOON
varying vec3 vViewPosition;
#include <common>
#include <batching_pars_vertex>
#include <uv_pars_vertex>
#include <displacementmap_pars_vertex>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <normal_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <shadowmap_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <normal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <displacementmap_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	vViewPosition = - mvPosition.xyz;
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,N1=`#define TOON
uniform vec3 diffuse;
uniform vec3 emissive;
uniform float opacity;
#include <common>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <aomap_pars_fragment>
#include <lightmap_pars_fragment>
#include <emissivemap_pars_fragment>
#include <gradientmap_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <lights_toon_pars_fragment>
#include <shadowmap_pars_fragment>
#include <bumpmap_pars_fragment>
#include <normalmap_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	ReflectedLight reflectedLight = ReflectedLight( vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ), vec3( 0.0 ) );
	vec3 totalEmissiveRadiance = emissive;
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <color_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	#include <normal_fragment_begin>
	#include <normal_fragment_maps>
	#include <emissivemap_fragment>
	#include <lights_toon_fragment>
	#include <lights_fragment_begin>
	#include <lights_fragment_maps>
	#include <lights_fragment_end>
	#include <aomap_fragment>
	vec3 outgoingLight = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse + totalEmissiveRadiance;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
	#include <dithering_fragment>
}`,U1=`uniform float size;
uniform float scale;
#include <common>
#include <color_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
#ifdef USE_POINTS_UV
	varying vec2 vUv;
	uniform mat3 uvTransform;
#endif
void main() {
	#ifdef USE_POINTS_UV
		vUv = ( uvTransform * vec3( uv, 1 ) ).xy;
	#endif
	#include <color_vertex>
	#include <morphinstance_vertex>
	#include <morphcolor_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <project_vertex>
	gl_PointSize = size;
	#ifdef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) gl_PointSize *= ( scale / - mvPosition.z );
	#endif
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <worldpos_vertex>
	#include <fog_vertex>
}`,F1=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <color_pars_fragment>
#include <map_particle_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_particle_fragment>
	#include <color_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,O1=`#include <common>
#include <batching_pars_vertex>
#include <fog_pars_vertex>
#include <morphtarget_pars_vertex>
#include <skinning_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <shadowmap_pars_vertex>
void main() {
	#include <batching_vertex>
	#include <beginnormal_vertex>
	#include <morphinstance_vertex>
	#include <morphnormal_vertex>
	#include <skinbase_vertex>
	#include <skinnormal_vertex>
	#include <defaultnormal_vertex>
	#include <begin_vertex>
	#include <morphtarget_vertex>
	#include <skinning_vertex>
	#include <project_vertex>
	#include <logdepthbuf_vertex>
	#include <worldpos_vertex>
	#include <shadowmap_vertex>
	#include <fog_vertex>
}`,B1=`uniform vec3 color;
uniform float opacity;
#include <common>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <logdepthbuf_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
void main() {
	#include <logdepthbuf_fragment>
	gl_FragColor = vec4( color, opacity * ( 1.0 - getShadowMask() ) );
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
	#include <premultiplied_alpha_fragment>
}`,k1=`uniform float rotation;
uniform vec2 center;
#include <common>
#include <uv_pars_vertex>
#include <fog_pars_vertex>
#include <logdepthbuf_pars_vertex>
#include <clipping_planes_pars_vertex>
void main() {
	#include <uv_vertex>
	vec4 mvPosition = modelViewMatrix[ 3 ];
	vec2 scale = vec2( length( modelMatrix[ 0 ].xyz ), length( modelMatrix[ 1 ].xyz ) );
	#ifndef USE_SIZEATTENUATION
		bool isPerspective = isPerspectiveMatrix( projectionMatrix );
		if ( isPerspective ) scale *= - mvPosition.z;
	#endif
	vec2 alignedPosition = ( position.xy - ( center - vec2( 0.5 ) ) ) * scale;
	vec2 rotatedPosition;
	rotatedPosition.x = cos( rotation ) * alignedPosition.x - sin( rotation ) * alignedPosition.y;
	rotatedPosition.y = sin( rotation ) * alignedPosition.x + cos( rotation ) * alignedPosition.y;
	mvPosition.xy += rotatedPosition;
	gl_Position = projectionMatrix * mvPosition;
	#include <logdepthbuf_vertex>
	#include <clipping_planes_vertex>
	#include <fog_vertex>
}`,V1=`uniform vec3 diffuse;
uniform float opacity;
#include <common>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <alphahash_pars_fragment>
#include <fog_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
void main() {
	vec4 diffuseColor = vec4( diffuse, opacity );
	#include <clipping_planes_fragment>
	vec3 outgoingLight = vec3( 0.0 );
	#include <logdepthbuf_fragment>
	#include <map_fragment>
	#include <alphamap_fragment>
	#include <alphatest_fragment>
	#include <alphahash_fragment>
	outgoingLight = diffuseColor.rgb;
	#include <opaque_fragment>
	#include <tonemapping_fragment>
	#include <colorspace_fragment>
	#include <fog_fragment>
}`,ut={alphahash_fragment:ay,alphahash_pars_fragment:ly,alphamap_fragment:cy,alphamap_pars_fragment:uy,alphatest_fragment:dy,alphatest_pars_fragment:fy,aomap_fragment:hy,aomap_pars_fragment:py,batching_pars_vertex:my,batching_vertex:gy,begin_vertex:_y,beginnormal_vertex:vy,bsdfs:xy,iridescence_fragment:Sy,bumpmap_pars_fragment:My,clipping_planes_fragment:yy,clipping_planes_pars_fragment:by,clipping_planes_pars_vertex:Ey,clipping_planes_vertex:Ty,color_fragment:Ay,color_pars_fragment:wy,color_pars_vertex:Cy,color_vertex:Ry,common:Py,cube_uv_reflection_fragment:Iy,defaultnormal_vertex:Ly,displacementmap_pars_vertex:Dy,displacementmap_vertex:Ny,emissivemap_fragment:Uy,emissivemap_pars_fragment:Fy,colorspace_fragment:Oy,colorspace_pars_fragment:By,envmap_fragment:ky,envmap_common_pars_fragment:Vy,envmap_pars_fragment:zy,envmap_pars_vertex:Gy,envmap_physical_pars_fragment:Qy,envmap_vertex:Hy,fog_vertex:Wy,fog_pars_vertex:$y,fog_fragment:Xy,fog_pars_fragment:qy,gradientmap_pars_fragment:Yy,lightmap_pars_fragment:jy,lights_lambert_fragment:Ky,lights_lambert_pars_fragment:Zy,lights_pars_begin:Jy,lights_toon_fragment:eb,lights_toon_pars_fragment:tb,lights_phong_fragment:nb,lights_phong_pars_fragment:ib,lights_physical_fragment:sb,lights_physical_pars_fragment:rb,lights_fragment_begin:ob,lights_fragment_maps:ab,lights_fragment_end:lb,lightprobes_pars_fragment:cb,logdepthbuf_fragment:ub,logdepthbuf_pars_fragment:db,logdepthbuf_pars_vertex:fb,logdepthbuf_vertex:hb,map_fragment:pb,map_pars_fragment:mb,map_particle_fragment:gb,map_particle_pars_fragment:_b,metalnessmap_fragment:vb,metalnessmap_pars_fragment:xb,morphinstance_vertex:Sb,morphcolor_vertex:Mb,morphnormal_vertex:yb,morphtarget_pars_vertex:bb,morphtarget_vertex:Eb,normal_fragment_begin:Tb,normal_fragment_maps:Ab,normal_pars_fragment:wb,normal_pars_vertex:Cb,normal_vertex:Rb,normalmap_pars_fragment:Pb,clearcoat_normal_fragment_begin:Ib,clearcoat_normal_fragment_maps:Lb,clearcoat_pars_fragment:Db,iridescence_pars_fragment:Nb,opaque_fragment:Ub,packing:Fb,premultiplied_alpha_fragment:Ob,project_vertex:Bb,dithering_fragment:kb,dithering_pars_fragment:Vb,roughnessmap_fragment:zb,roughnessmap_pars_fragment:Gb,shadowmap_pars_fragment:Hb,shadowmap_pars_vertex:Wb,shadowmap_vertex:$b,shadowmask_pars_fragment:Xb,skinbase_vertex:qb,skinning_pars_vertex:Yb,skinning_vertex:jb,skinnormal_vertex:Kb,specularmap_fragment:Zb,specularmap_pars_fragment:Jb,tonemapping_fragment:Qb,tonemapping_pars_fragment:e1,transmission_fragment:t1,transmission_pars_fragment:n1,uv_pars_fragment:i1,uv_pars_vertex:s1,uv_vertex:r1,worldpos_vertex:o1,background_vert:a1,background_frag:l1,backgroundCube_vert:c1,backgroundCube_frag:u1,cube_vert:d1,cube_frag:f1,depth_vert:h1,depth_frag:p1,distance_vert:m1,distance_frag:g1,equirect_vert:_1,equirect_frag:v1,linedashed_vert:x1,linedashed_frag:S1,meshbasic_vert:M1,meshbasic_frag:y1,meshlambert_vert:b1,meshlambert_frag:E1,meshmatcap_vert:T1,meshmatcap_frag:A1,meshnormal_vert:w1,meshnormal_frag:C1,meshphong_vert:R1,meshphong_frag:P1,meshphysical_vert:I1,meshphysical_frag:L1,meshtoon_vert:D1,meshtoon_frag:N1,points_vert:U1,points_frag:F1,shadow_vert:O1,shadow_frag:B1,sprite_vert:k1,sprite_frag:V1},Ue={common:{diffuse:{value:new _t(16777215)},opacity:{value:1},map:{value:null},mapTransform:{value:new ot},alphaMap:{value:null},alphaMapTransform:{value:new ot},alphaTest:{value:0}},specularmap:{specularMap:{value:null},specularMapTransform:{value:new ot}},envmap:{envMap:{value:null},envMapRotation:{value:new ot},reflectivity:{value:1},ior:{value:1.5},refractionRatio:{value:.98},dfgLUT:{value:null}},aomap:{aoMap:{value:null},aoMapIntensity:{value:1},aoMapTransform:{value:new ot}},lightmap:{lightMap:{value:null},lightMapIntensity:{value:1},lightMapTransform:{value:new ot}},bumpmap:{bumpMap:{value:null},bumpMapTransform:{value:new ot},bumpScale:{value:1}},normalmap:{normalMap:{value:null},normalMapTransform:{value:new ot},normalScale:{value:new xt(1,1)}},displacementmap:{displacementMap:{value:null},displacementMapTransform:{value:new ot},displacementScale:{value:1},displacementBias:{value:0}},emissivemap:{emissiveMap:{value:null},emissiveMapTransform:{value:new ot}},metalnessmap:{metalnessMap:{value:null},metalnessMapTransform:{value:new ot}},roughnessmap:{roughnessMap:{value:null},roughnessMapTransform:{value:new ot}},gradientmap:{gradientMap:{value:null}},fog:{fogDensity:{value:25e-5},fogNear:{value:1},fogFar:{value:2e3},fogColor:{value:new _t(16777215)}},lights:{ambientLightColor:{value:[]},lightProbe:{value:[]},directionalLights:{value:[],properties:{direction:{},color:{}}},directionalLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},directionalShadowMatrix:{value:[]},spotLights:{value:[],properties:{color:{},position:{},direction:{},distance:{},coneCos:{},penumbraCos:{},decay:{}}},spotLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{}}},spotLightMap:{value:[]},spotLightMatrix:{value:[]},pointLights:{value:[],properties:{color:{},position:{},decay:{},distance:{}}},pointLightShadows:{value:[],properties:{shadowIntensity:1,shadowBias:{},shadowNormalBias:{},shadowRadius:{},shadowMapSize:{},shadowCameraNear:{},shadowCameraFar:{}}},pointShadowMatrix:{value:[]},hemisphereLights:{value:[],properties:{direction:{},skyColor:{},groundColor:{}}},rectAreaLights:{value:[],properties:{color:{},position:{},width:{},height:{}}},ltc_1:{value:null},ltc_2:{value:null},probesSH:{value:null},probesMin:{value:new te},probesMax:{value:new te},probesResolution:{value:new te}},points:{diffuse:{value:new _t(16777215)},opacity:{value:1},size:{value:1},scale:{value:1},map:{value:null},alphaMap:{value:null},alphaMapTransform:{value:new ot},alphaTest:{value:0},uvTransform:{value:new ot}},sprite:{diffuse:{value:new _t(16777215)},opacity:{value:1},center:{value:new xt(.5,.5)},rotation:{value:0},map:{value:null},mapTransform:{value:new ot},alphaMap:{value:null},alphaMapTransform:{value:new ot},alphaTest:{value:0}}},ii={basic:{uniforms:fn([Ue.common,Ue.specularmap,Ue.envmap,Ue.aomap,Ue.lightmap,Ue.fog]),vertexShader:ut.meshbasic_vert,fragmentShader:ut.meshbasic_frag},lambert:{uniforms:fn([Ue.common,Ue.specularmap,Ue.envmap,Ue.aomap,Ue.lightmap,Ue.emissivemap,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,Ue.fog,Ue.lights,{emissive:{value:new _t(0)},envMapIntensity:{value:1}}]),vertexShader:ut.meshlambert_vert,fragmentShader:ut.meshlambert_frag},phong:{uniforms:fn([Ue.common,Ue.specularmap,Ue.envmap,Ue.aomap,Ue.lightmap,Ue.emissivemap,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,Ue.fog,Ue.lights,{emissive:{value:new _t(0)},specular:{value:new _t(1118481)},shininess:{value:30},envMapIntensity:{value:1}}]),vertexShader:ut.meshphong_vert,fragmentShader:ut.meshphong_frag},standard:{uniforms:fn([Ue.common,Ue.envmap,Ue.aomap,Ue.lightmap,Ue.emissivemap,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,Ue.roughnessmap,Ue.metalnessmap,Ue.fog,Ue.lights,{emissive:{value:new _t(0)},roughness:{value:1},metalness:{value:0},envMapIntensity:{value:1}}]),vertexShader:ut.meshphysical_vert,fragmentShader:ut.meshphysical_frag},toon:{uniforms:fn([Ue.common,Ue.aomap,Ue.lightmap,Ue.emissivemap,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,Ue.gradientmap,Ue.fog,Ue.lights,{emissive:{value:new _t(0)}}]),vertexShader:ut.meshtoon_vert,fragmentShader:ut.meshtoon_frag},matcap:{uniforms:fn([Ue.common,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,Ue.fog,{matcap:{value:null}}]),vertexShader:ut.meshmatcap_vert,fragmentShader:ut.meshmatcap_frag},points:{uniforms:fn([Ue.points,Ue.fog]),vertexShader:ut.points_vert,fragmentShader:ut.points_frag},dashed:{uniforms:fn([Ue.common,Ue.fog,{scale:{value:1},dashSize:{value:1},totalSize:{value:2}}]),vertexShader:ut.linedashed_vert,fragmentShader:ut.linedashed_frag},depth:{uniforms:fn([Ue.common,Ue.displacementmap]),vertexShader:ut.depth_vert,fragmentShader:ut.depth_frag},normal:{uniforms:fn([Ue.common,Ue.bumpmap,Ue.normalmap,Ue.displacementmap,{opacity:{value:1}}]),vertexShader:ut.meshnormal_vert,fragmentShader:ut.meshnormal_frag},sprite:{uniforms:fn([Ue.sprite,Ue.fog]),vertexShader:ut.sprite_vert,fragmentShader:ut.sprite_frag},background:{uniforms:{uvTransform:{value:new ot},t2D:{value:null},backgroundIntensity:{value:1}},vertexShader:ut.background_vert,fragmentShader:ut.background_frag},backgroundCube:{uniforms:{envMap:{value:null},backgroundBlurriness:{value:0},backgroundIntensity:{value:1},backgroundRotation:{value:new ot}},vertexShader:ut.backgroundCube_vert,fragmentShader:ut.backgroundCube_frag},cube:{uniforms:{tCube:{value:null},tFlip:{value:-1},opacity:{value:1}},vertexShader:ut.cube_vert,fragmentShader:ut.cube_frag},equirect:{uniforms:{tEquirect:{value:null}},vertexShader:ut.equirect_vert,fragmentShader:ut.equirect_frag},distance:{uniforms:fn([Ue.common,Ue.displacementmap,{referencePosition:{value:new te},nearDistance:{value:1},farDistance:{value:1e3}}]),vertexShader:ut.distance_vert,fragmentShader:ut.distance_frag},shadow:{uniforms:fn([Ue.lights,Ue.fog,{color:{value:new _t(0)},opacity:{value:1}}]),vertexShader:ut.shadow_vert,fragmentShader:ut.shadow_frag}};ii.physical={uniforms:fn([ii.standard.uniforms,{clearcoat:{value:0},clearcoatMap:{value:null},clearcoatMapTransform:{value:new ot},clearcoatNormalMap:{value:null},clearcoatNormalMapTransform:{value:new ot},clearcoatNormalScale:{value:new xt(1,1)},clearcoatRoughness:{value:0},clearcoatRoughnessMap:{value:null},clearcoatRoughnessMapTransform:{value:new ot},dispersion:{value:0},iridescence:{value:0},iridescenceMap:{value:null},iridescenceMapTransform:{value:new ot},iridescenceIOR:{value:1.3},iridescenceThicknessMinimum:{value:100},iridescenceThicknessMaximum:{value:400},iridescenceThicknessMap:{value:null},iridescenceThicknessMapTransform:{value:new ot},sheen:{value:0},sheenColor:{value:new _t(0)},sheenColorMap:{value:null},sheenColorMapTransform:{value:new ot},sheenRoughness:{value:1},sheenRoughnessMap:{value:null},sheenRoughnessMapTransform:{value:new ot},transmission:{value:0},transmissionMap:{value:null},transmissionMapTransform:{value:new ot},transmissionSamplerSize:{value:new xt},transmissionSamplerMap:{value:null},thickness:{value:0},thicknessMap:{value:null},thicknessMapTransform:{value:new ot},attenuationDistance:{value:0},attenuationColor:{value:new _t(0)},specularColor:{value:new _t(1,1,1)},specularColorMap:{value:null},specularColorMapTransform:{value:new ot},specularIntensity:{value:1},specularIntensityMap:{value:null},specularIntensityMapTransform:{value:new ot},anisotropyVector:{value:new xt},anisotropyMap:{value:null},anisotropyMapTransform:{value:new ot}}]),vertexShader:ut.meshphysical_vert,fragmentShader:ut.meshphysical_frag};const Zo={r:0,b:0,g:0},z1=new $t,Gm=new ot;Gm.set(-1,0,0,0,1,0,0,0,1);function G1(t,e,n,i,s,r){const o=new _t(0);let a=s===!0?0:1,l,c,u=null,f=0,d=null;function p(v){let w=v.isScene===!0?v.background:null;if(w&&w.isTexture){const b=v.backgroundBlurriness>0;w=e.get(w,b)}return w}function g(v){let w=!1;const b=p(v);b===null?_(o,a):b&&b.isColor&&(_(b,1),w=!0);const L=t.xr.getEnvironmentBlendMode();L==="additive"?n.buffers.color.setClear(0,0,0,1,r):L==="alpha-blend"&&n.buffers.color.setClear(0,0,0,0,r),(t.autoClear||w)&&(n.buffers.depth.setTest(!0),n.buffers.depth.setMask(!0),n.buffers.color.setMask(!0),t.clear(t.autoClearColor,t.autoClearDepth,t.autoClearStencil))}function M(v,w){const b=p(w);b&&(b.isCubeTexture||b.mapping===qa)?(c===void 0&&(c=new Jt(new Eo(1,1,1),new fi({name:"BackgroundCubeMaterial",uniforms:Mr(ii.backgroundCube.uniforms),vertexShader:ii.backgroundCube.vertexShader,fragmentShader:ii.backgroundCube.fragmentShader,side:xn,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),c.geometry.deleteAttribute("normal"),c.geometry.deleteAttribute("uv"),c.onBeforeRender=function(L,C,T){this.matrixWorld.copyPosition(T.matrixWorld)},Object.defineProperty(c.material,"envMap",{get:function(){return this.uniforms.envMap.value}}),i.update(c)),c.material.uniforms.envMap.value=b,c.material.uniforms.backgroundBlurriness.value=w.backgroundBlurriness,c.material.uniforms.backgroundIntensity.value=w.backgroundIntensity,c.material.uniforms.backgroundRotation.value.setFromMatrix4(z1.makeRotationFromEuler(w.backgroundRotation)).transpose(),b.isCubeTexture&&b.isRenderTargetTexture===!1&&c.material.uniforms.backgroundRotation.value.premultiply(Gm),c.material.toneMapped=ht.getTransfer(b.colorSpace)!==Tt,(u!==b||f!==b.version||d!==t.toneMapping)&&(c.material.needsUpdate=!0,u=b,f=b.version,d=t.toneMapping),c.layers.enableAll(),v.unshift(c,c.geometry,c.material,0,0,null)):b&&b.isTexture&&(l===void 0&&(l=new Jt(new Ya(2,2),new fi({name:"BackgroundMaterial",uniforms:Mr(ii.background.uniforms),vertexShader:ii.background.vertexShader,fragmentShader:ii.background.fragmentShader,side:as,depthTest:!1,depthWrite:!1,fog:!1,allowOverride:!1})),l.geometry.deleteAttribute("normal"),Object.defineProperty(l.material,"map",{get:function(){return this.uniforms.t2D.value}}),i.update(l)),l.material.uniforms.t2D.value=b,l.material.uniforms.backgroundIntensity.value=w.backgroundIntensity,l.material.toneMapped=ht.getTransfer(b.colorSpace)!==Tt,b.matrixAutoUpdate===!0&&b.updateMatrix(),l.material.uniforms.uvTransform.value.copy(b.matrix),(u!==b||f!==b.version||d!==t.toneMapping)&&(l.material.needsUpdate=!0,u=b,f=b.version,d=t.toneMapping),l.layers.enableAll(),v.unshift(l,l.geometry,l.material,0,0,null))}function _(v,w){v.getRGB(Zo,Bm(t)),n.buffers.color.setClear(Zo.r,Zo.g,Zo.b,w,r)}function m(){c!==void 0&&(c.geometry.dispose(),c.material.dispose(),c=void 0),l!==void 0&&(l.geometry.dispose(),l.material.dispose(),l=void 0)}return{getClearColor:function(){return o},setClearColor:function(v,w=1){o.set(v),a=w,_(o,a)},getClearAlpha:function(){return a},setClearAlpha:function(v){a=v,_(o,a)},render:g,addToRenderList:M,dispose:m}}function H1(t,e){const n=t.getParameter(t.MAX_VERTEX_ATTRIBS),i={},s=d(null);let r=s,o=!1;function a(D,F,Z,ee,G){let q=!1;const k=f(D,ee,Z,F);r!==k&&(r=k,c(r.object)),q=p(D,ee,Z,G),q&&g(D,ee,Z,G),G!==null&&e.update(G,t.ELEMENT_ARRAY_BUFFER),(q||o)&&(o=!1,b(D,F,Z,ee),G!==null&&t.bindBuffer(t.ELEMENT_ARRAY_BUFFER,e.get(G).buffer))}function l(){return t.createVertexArray()}function c(D){return t.bindVertexArray(D)}function u(D){return t.deleteVertexArray(D)}function f(D,F,Z,ee){const G=ee.wireframe===!0;let q=i[F.id];q===void 0&&(q={},i[F.id]=q);const k=D.isInstancedMesh===!0?D.id:0;let I=q[k];I===void 0&&(I={},q[k]=I);let R=I[Z.id];R===void 0&&(R={},I[Z.id]=R);let re=R[G];return re===void 0&&(re=d(l()),R[G]=re),re}function d(D){const F=[],Z=[],ee=[];for(let G=0;G<n;G++)F[G]=0,Z[G]=0,ee[G]=0;return{geometry:null,program:null,wireframe:!1,newAttributes:F,enabledAttributes:Z,attributeDivisors:ee,object:D,attributes:{},index:null}}function p(D,F,Z,ee){const G=r.attributes,q=F.attributes;let k=0;const I=Z.getAttributes();for(const R in I)if(I[R].location>=0){const Me=G[R];let he=q[R];if(he===void 0&&(R==="instanceMatrix"&&D.instanceMatrix&&(he=D.instanceMatrix),R==="instanceColor"&&D.instanceColor&&(he=D.instanceColor)),Me===void 0||Me.attribute!==he||he&&Me.data!==he.data)return!0;k++}return r.attributesNum!==k||r.index!==ee}function g(D,F,Z,ee){const G={},q=F.attributes;let k=0;const I=Z.getAttributes();for(const R in I)if(I[R].location>=0){let Me=q[R];Me===void 0&&(R==="instanceMatrix"&&D.instanceMatrix&&(Me=D.instanceMatrix),R==="instanceColor"&&D.instanceColor&&(Me=D.instanceColor));const he={};he.attribute=Me,Me&&Me.data&&(he.data=Me.data),G[R]=he,k++}r.attributes=G,r.attributesNum=k,r.index=ee}function M(){const D=r.newAttributes;for(let F=0,Z=D.length;F<Z;F++)D[F]=0}function _(D){m(D,0)}function m(D,F){const Z=r.newAttributes,ee=r.enabledAttributes,G=r.attributeDivisors;Z[D]=1,ee[D]===0&&(t.enableVertexAttribArray(D),ee[D]=1),G[D]!==F&&(t.vertexAttribDivisor(D,F),G[D]=F)}function v(){const D=r.newAttributes,F=r.enabledAttributes;for(let Z=0,ee=F.length;Z<ee;Z++)F[Z]!==D[Z]&&(t.disableVertexAttribArray(Z),F[Z]=0)}function w(D,F,Z,ee,G,q,k){k===!0?t.vertexAttribIPointer(D,F,Z,G,q):t.vertexAttribPointer(D,F,Z,ee,G,q)}function b(D,F,Z,ee){M();const G=ee.attributes,q=Z.getAttributes(),k=F.defaultAttributeValues;for(const I in q){const R=q[I];if(R.location>=0){let re=G[I];if(re===void 0&&(I==="instanceMatrix"&&D.instanceMatrix&&(re=D.instanceMatrix),I==="instanceColor"&&D.instanceColor&&(re=D.instanceColor)),re!==void 0){const Me=re.normalized,he=re.itemSize,He=e.get(re);if(He===void 0)continue;const rt=He.buffer,Ke=He.type,H=He.bytesPerElement,N=Ke===t.INT||Ke===t.UNSIGNED_INT||re.gpuType===Uu;if(re.isInterleavedBufferAttribute){const z=re.data,Q=z.stride,xe=re.offset;if(z.isInstancedInterleavedBuffer){for(let be=0;be<R.locationSize;be++)m(R.location+be,z.meshPerAttribute);D.isInstancedMesh!==!0&&ee._maxInstanceCount===void 0&&(ee._maxInstanceCount=z.meshPerAttribute*z.count)}else for(let be=0;be<R.locationSize;be++)_(R.location+be);t.bindBuffer(t.ARRAY_BUFFER,rt);for(let be=0;be<R.locationSize;be++)w(R.location+be,he/R.locationSize,Ke,Me,Q*H,(xe+he/R.locationSize*be)*H,N)}else{if(re.isInstancedBufferAttribute){for(let z=0;z<R.locationSize;z++)m(R.location+z,re.meshPerAttribute);D.isInstancedMesh!==!0&&ee._maxInstanceCount===void 0&&(ee._maxInstanceCount=re.meshPerAttribute*re.count)}else for(let z=0;z<R.locationSize;z++)_(R.location+z);t.bindBuffer(t.ARRAY_BUFFER,rt);for(let z=0;z<R.locationSize;z++)w(R.location+z,he/R.locationSize,Ke,Me,he*H,he/R.locationSize*z*H,N)}}else if(k!==void 0){const Me=k[I];if(Me!==void 0)switch(Me.length){case 2:t.vertexAttrib2fv(R.location,Me);break;case 3:t.vertexAttrib3fv(R.location,Me);break;case 4:t.vertexAttrib4fv(R.location,Me);break;default:t.vertexAttrib1fv(R.location,Me)}}}}v()}function L(){E();for(const D in i){const F=i[D];for(const Z in F){const ee=F[Z];for(const G in ee){const q=ee[G];for(const k in q)u(q[k].object),delete q[k];delete ee[G]}}delete i[D]}}function C(D){if(i[D.id]===void 0)return;const F=i[D.id];for(const Z in F){const ee=F[Z];for(const G in ee){const q=ee[G];for(const k in q)u(q[k].object),delete q[k];delete ee[G]}}delete i[D.id]}function T(D){for(const F in i){const Z=i[F];for(const ee in Z){const G=Z[ee];if(G[D.id]===void 0)continue;const q=G[D.id];for(const k in q)u(q[k].object),delete q[k];delete G[D.id]}}}function x(D){for(const F in i){const Z=i[F],ee=D.isInstancedMesh===!0?D.id:0,G=Z[ee];if(G!==void 0){for(const q in G){const k=G[q];for(const I in k)u(k[I].object),delete k[I];delete G[q]}delete Z[ee],Object.keys(Z).length===0&&delete i[F]}}}function E(){V(),o=!0,r!==s&&(r=s,c(r.object))}function V(){s.geometry=null,s.program=null,s.wireframe=!1}return{setup:a,reset:E,resetDefaultState:V,dispose:L,releaseStatesOfGeometry:C,releaseStatesOfObject:x,releaseStatesOfProgram:T,initAttributes:M,enableAttribute:_,disableUnusedAttributes:v}}function W1(t,e,n){let i;function s(l){i=l}function r(l,c){t.drawArrays(i,l,c),n.update(c,i,1)}function o(l,c,u){u!==0&&(t.drawArraysInstanced(i,l,c,u),n.update(c,i,u))}function a(l,c,u){if(u===0)return;e.get("WEBGL_multi_draw").multiDrawArraysWEBGL(i,l,0,c,0,u);let d=0;for(let p=0;p<u;p++)d+=c[p];n.update(d,i,1)}this.setMode=s,this.render=r,this.renderInstances=o,this.renderMultiDraw=a}function $1(t,e,n,i){let s;function r(){if(s!==void 0)return s;if(e.has("EXT_texture_filter_anisotropic")===!0){const T=e.get("EXT_texture_filter_anisotropic");s=t.getParameter(T.MAX_TEXTURE_MAX_ANISOTROPY_EXT)}else s=0;return s}function o(T){return!(T!==Bn&&i.convert(T)!==t.getParameter(t.IMPLEMENTATION_COLOR_READ_FORMAT))}function a(T){const x=T===Fi&&(e.has("EXT_color_buffer_half_float")||e.has("EXT_color_buffer_float"));return!(T!==Tn&&i.convert(T)!==t.getParameter(t.IMPLEMENTATION_COLOR_READ_TYPE)&&T!==ri&&!x)}function l(T){if(T==="highp"){if(t.getShaderPrecisionFormat(t.VERTEX_SHADER,t.HIGH_FLOAT).precision>0&&t.getShaderPrecisionFormat(t.FRAGMENT_SHADER,t.HIGH_FLOAT).precision>0)return"highp";T="mediump"}return T==="mediump"&&t.getShaderPrecisionFormat(t.VERTEX_SHADER,t.MEDIUM_FLOAT).precision>0&&t.getShaderPrecisionFormat(t.FRAGMENT_SHADER,t.MEDIUM_FLOAT).precision>0?"mediump":"lowp"}let c=n.precision!==void 0?n.precision:"highp";const u=l(c);u!==c&&(tt("WebGLRenderer:",c,"not supported, using",u,"instead."),c=u);const f=n.logarithmicDepthBuffer===!0,d=n.reversedDepthBuffer===!0&&e.has("EXT_clip_control");n.reversedDepthBuffer===!0&&d===!1&&tt("WebGLRenderer: Unable to use reversed depth buffer due to missing EXT_clip_control extension. Fallback to default depth buffer.");const p=t.getParameter(t.MAX_TEXTURE_IMAGE_UNITS),g=t.getParameter(t.MAX_VERTEX_TEXTURE_IMAGE_UNITS),M=t.getParameter(t.MAX_TEXTURE_SIZE),_=t.getParameter(t.MAX_CUBE_MAP_TEXTURE_SIZE),m=t.getParameter(t.MAX_VERTEX_ATTRIBS),v=t.getParameter(t.MAX_VERTEX_UNIFORM_VECTORS),w=t.getParameter(t.MAX_VARYING_VECTORS),b=t.getParameter(t.MAX_FRAGMENT_UNIFORM_VECTORS),L=t.getParameter(t.MAX_SAMPLES),C=t.getParameter(t.SAMPLES);return{isWebGL2:!0,getMaxAnisotropy:r,getMaxPrecision:l,textureFormatReadable:o,textureTypeReadable:a,precision:c,logarithmicDepthBuffer:f,reversedDepthBuffer:d,maxTextures:p,maxVertexTextures:g,maxTextureSize:M,maxCubemapSize:_,maxAttributes:m,maxVertexUniforms:v,maxVaryings:w,maxFragmentUniforms:b,maxSamples:L,samples:C}}function X1(t){const e=this;let n=null,i=0,s=!1,r=!1;const o=new Ss,a=new ot,l={value:null,needsUpdate:!1};this.uniform=l,this.numPlanes=0,this.numIntersection=0,this.init=function(f,d){const p=f.length!==0||d||i!==0||s;return s=d,i=f.length,p},this.beginShadows=function(){r=!0,u(null)},this.endShadows=function(){r=!1},this.setGlobalState=function(f,d){n=u(f,d,0)},this.setState=function(f,d,p){const g=f.clippingPlanes,M=f.clipIntersection,_=f.clipShadows,m=t.get(f);if(!s||g===null||g.length===0||r&&!_)r?u(null):c();else{const v=r?0:i,w=v*4;let b=m.clippingState||null;l.value=b,b=u(g,d,w,p);for(let L=0;L!==w;++L)b[L]=n[L];m.clippingState=b,this.numIntersection=M?this.numPlanes:0,this.numPlanes+=v}};function c(){l.value!==n&&(l.value=n,l.needsUpdate=i>0),e.numPlanes=i,e.numIntersection=0}function u(f,d,p,g){const M=f!==null?f.length:0;let _=null;if(M!==0){if(_=l.value,g!==!0||_===null){const m=p+M*4,v=d.matrixWorldInverse;a.getNormalMatrix(v),(_===null||_.length<m)&&(_=new Float32Array(m));for(let w=0,b=p;w!==M;++w,b+=4)o.copy(f[w]).applyMatrix4(v,a),o.normal.toArray(_,b),_[b+3]=o.constant}l.value=_,l.needsUpdate=!0}return e.numPlanes=M,e.numIntersection=0,_}}const ss=4,Zf=[.125,.215,.35,.446,.526,.582],Es=20,q1=256,Or=new qu,Jf=new _t;let $l=null,Xl=0,ql=0,Yl=!1;const Y1=new te;class Qf{constructor(e){this._renderer=e,this._pingPongRenderTarget=null,this._lodMax=0,this._cubeSize=0,this._sizeLods=[],this._sigmas=[],this._lodMeshes=[],this._backgroundBox=null,this._cubemapMaterial=null,this._equirectMaterial=null,this._blurMaterial=null,this._ggxMaterial=null}fromScene(e,n=0,i=.1,s=100,r={}){const{size:o=256,position:a=Y1}=r;$l=this._renderer.getRenderTarget(),Xl=this._renderer.getActiveCubeFace(),ql=this._renderer.getActiveMipmapLevel(),Yl=this._renderer.xr.enabled,this._renderer.xr.enabled=!1,this._setSize(o);const l=this._allocateTargets();return l.depthBuffer=!0,this._sceneToCubeUV(e,i,s,l,a),n>0&&this._blur(l,0,0,n),this._applyPMREM(l),this._cleanup(l),l}fromEquirectangular(e,n=null){return this._fromTexture(e,n)}fromCubemap(e,n=null){return this._fromTexture(e,n)}compileCubemapShader(){this._cubemapMaterial===null&&(this._cubemapMaterial=nh(),this._compileMaterial(this._cubemapMaterial))}compileEquirectangularShader(){this._equirectMaterial===null&&(this._equirectMaterial=th(),this._compileMaterial(this._equirectMaterial))}dispose(){this._dispose(),this._cubemapMaterial!==null&&this._cubemapMaterial.dispose(),this._equirectMaterial!==null&&this._equirectMaterial.dispose(),this._backgroundBox!==null&&(this._backgroundBox.geometry.dispose(),this._backgroundBox.material.dispose())}_setSize(e){this._lodMax=Math.floor(Math.log2(e)),this._cubeSize=Math.pow(2,this._lodMax)}_dispose(){this._blurMaterial!==null&&this._blurMaterial.dispose(),this._ggxMaterial!==null&&this._ggxMaterial.dispose(),this._pingPongRenderTarget!==null&&this._pingPongRenderTarget.dispose();for(let e=0;e<this._lodMeshes.length;e++)this._lodMeshes[e].geometry.dispose()}_cleanup(e){this._renderer.setRenderTarget($l,Xl,ql),this._renderer.xr.enabled=Yl,e.scissorTest=!1,Qs(e,0,0,e.width,e.height)}_fromTexture(e,n){e.mapping===Ls||e.mapping===xr?this._setSize(e.image.length===0?16:e.image[0].width||e.image[0].image.width):this._setSize(e.image.width/4),$l=this._renderer.getRenderTarget(),Xl=this._renderer.getActiveCubeFace(),ql=this._renderer.getActiveMipmapLevel(),Yl=this._renderer.xr.enabled,this._renderer.xr.enabled=!1;const i=n||this._allocateTargets();return this._textureToCubeUV(e,i),this._applyPMREM(i),this._cleanup(i),i}_allocateTargets(){const e=3*Math.max(this._cubeSize,112),n=4*this._cubeSize,i={magFilter:ln,minFilter:ln,generateMipmaps:!1,type:Fi,format:Bn,colorSpace:ya,depthBuffer:!1},s=eh(e,n,i);if(this._pingPongRenderTarget===null||this._pingPongRenderTarget.width!==e||this._pingPongRenderTarget.height!==n){this._pingPongRenderTarget!==null&&this._dispose(),this._pingPongRenderTarget=eh(e,n,i);const{_lodMax:r}=this;({lodMeshes:this._lodMeshes,sizeLods:this._sizeLods,sigmas:this._sigmas}=j1(r)),this._blurMaterial=Z1(r,e,n),this._ggxMaterial=K1(r,e,n)}return s}_compileMaterial(e){const n=new Jt(new $n,e);this._renderer.compile(n,Or)}_sceneToCubeUV(e,n,i,s,r){const l=new Dn(90,1,n,i),c=[1,-1,1,1,1,1],u=[1,1,1,-1,-1,-1],f=this._renderer,d=f.autoClear,p=f.toneMapping;f.getClearColor(Jf),f.toneMapping=li,f.autoClear=!1,f.state.buffers.depth.getReversed()&&(f.setRenderTarget(s),f.clearDepth(),f.setRenderTarget(null)),this._backgroundBox===null&&(this._backgroundBox=new Jt(new Eo,new sr({name:"PMREM.Background",side:xn,depthWrite:!1,depthTest:!1})));const M=this._backgroundBox,_=M.material;let m=!1;const v=e.background;v?v.isColor&&(_.color.copy(v),e.background=null,m=!0):(_.color.copy(Jf),m=!0);for(let w=0;w<6;w++){const b=w%3;b===0?(l.up.set(0,c[w],0),l.position.set(r.x,r.y,r.z),l.lookAt(r.x+u[w],r.y,r.z)):b===1?(l.up.set(0,0,c[w]),l.position.set(r.x,r.y,r.z),l.lookAt(r.x,r.y+u[w],r.z)):(l.up.set(0,c[w],0),l.position.set(r.x,r.y,r.z),l.lookAt(r.x,r.y,r.z+u[w]));const L=this._cubeSize;Qs(s,b*L,w>2?L:0,L,L),f.setRenderTarget(s),m&&f.render(M,l),f.render(e,l)}f.toneMapping=p,f.autoClear=d,e.background=v}_textureToCubeUV(e,n){const i=this._renderer,s=e.mapping===Ls||e.mapping===xr;s?(this._cubemapMaterial===null&&(this._cubemapMaterial=nh()),this._cubemapMaterial.uniforms.flipEnvMap.value=e.isRenderTargetTexture===!1?-1:1):this._equirectMaterial===null&&(this._equirectMaterial=th());const r=s?this._cubemapMaterial:this._equirectMaterial,o=this._lodMeshes[0];o.material=r;const a=r.uniforms;a.envMap.value=e;const l=this._cubeSize;Qs(n,0,0,3*l,2*l),i.setRenderTarget(n),i.render(o,Or)}_applyPMREM(e){const n=this._renderer,i=n.autoClear;n.autoClear=!1;const s=this._lodMeshes.length;for(let r=1;r<s;r++)this._applyGGXFilter(e,r-1,r);n.autoClear=i}_applyGGXFilter(e,n,i){const s=this._renderer,r=this._pingPongRenderTarget,o=this._ggxMaterial,a=this._lodMeshes[i];a.material=o;const l=o.uniforms,c=i/(this._lodMeshes.length-1),u=n/(this._lodMeshes.length-1),f=Math.sqrt(c*c-u*u),d=0+c*1.25,p=f*d,{_lodMax:g}=this,M=this._sizeLods[i],_=3*M*(i>g-ss?i-g+ss:0),m=4*(this._cubeSize-M);l.envMap.value=e.texture,l.roughness.value=p,l.mipInt.value=g-n,Qs(r,_,m,3*M,2*M),s.setRenderTarget(r),s.render(a,Or),l.envMap.value=r.texture,l.roughness.value=0,l.mipInt.value=g-i,Qs(e,_,m,3*M,2*M),s.setRenderTarget(e),s.render(a,Or)}_blur(e,n,i,s,r){const o=this._pingPongRenderTarget;this._halfBlur(e,o,n,i,s,"latitudinal",r),this._halfBlur(o,e,i,i,s,"longitudinal",r)}_halfBlur(e,n,i,s,r,o,a){const l=this._renderer,c=this._blurMaterial;o!=="latitudinal"&&o!=="longitudinal"&&gt("blur direction must be either latitudinal or longitudinal!");const u=3,f=this._lodMeshes[s];f.material=c;const d=c.uniforms,p=this._sizeLods[i]-1,g=isFinite(r)?Math.PI/(2*p):2*Math.PI/(2*Es-1),M=r/g,_=isFinite(r)?1+Math.floor(u*M):Es;_>Es&&tt(`sigmaRadians, ${r}, is too large and will clip, as it requested ${_} samples when the maximum is set to ${Es}`);const m=[];let v=0;for(let T=0;T<Es;++T){const x=T/M,E=Math.exp(-x*x/2);m.push(E),T===0?v+=E:T<_&&(v+=2*E)}for(let T=0;T<m.length;T++)m[T]=m[T]/v;d.envMap.value=e.texture,d.samples.value=_,d.weights.value=m,d.latitudinal.value=o==="latitudinal",a&&(d.poleAxis.value=a);const{_lodMax:w}=this;d.dTheta.value=g,d.mipInt.value=w-i;const b=this._sizeLods[s],L=3*b*(s>w-ss?s-w+ss:0),C=4*(this._cubeSize-b);Qs(n,L,C,3*b,2*b),l.setRenderTarget(n),l.render(f,Or)}}function j1(t){const e=[],n=[],i=[];let s=t;const r=t-ss+1+Zf.length;for(let o=0;o<r;o++){const a=Math.pow(2,s);e.push(a);let l=1/a;o>t-ss?l=Zf[o-t+ss-1]:o===0&&(l=0),n.push(l);const c=1/(a-2),u=-c,f=1+c,d=[u,u,f,u,f,f,u,u,f,f,u,f],p=6,g=6,M=3,_=2,m=1,v=new Float32Array(M*g*p),w=new Float32Array(_*g*p),b=new Float32Array(m*g*p);for(let C=0;C<p;C++){const T=C%3*2/3-1,x=C>2?0:-1,E=[T,x,0,T+2/3,x,0,T+2/3,x+1,0,T,x,0,T+2/3,x+1,0,T,x+1,0];v.set(E,M*g*C),w.set(d,_*g*C);const V=[C,C,C,C,C,C];b.set(V,m*g*C)}const L=new $n;L.setAttribute("position",new ui(v,M)),L.setAttribute("uv",new ui(w,_)),L.setAttribute("faceIndex",new ui(b,m)),i.push(new Jt(L,null)),s>ss&&s--}return{lodMeshes:i,sizeLods:e,sigmas:n}}function eh(t,e,n){const i=new ci(t,e,n);return i.texture.mapping=qa,i.texture.name="PMREM.cubeUv",i.scissorTest=!0,i}function Qs(t,e,n,i,s){t.viewport.set(e,n,i,s),t.scissor.set(e,n,i,s)}function K1(t,e,n){return new fi({name:"PMREMGGXConvolution",defines:{GGX_SAMPLES:q1,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/n,CUBEUV_MAX_MIP:`${t}.0`},uniforms:{envMap:{value:null},roughness:{value:0},mipInt:{value:0}},vertexShader:ja(),fragmentShader:`

			precision highp float;
			precision highp int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform float roughness;
			uniform float mipInt;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			#define PI 3.14159265359

			// Van der Corput radical inverse
			float radicalInverse_VdC(uint bits) {
				bits = (bits << 16u) | (bits >> 16u);
				bits = ((bits & 0x55555555u) << 1u) | ((bits & 0xAAAAAAAAu) >> 1u);
				bits = ((bits & 0x33333333u) << 2u) | ((bits & 0xCCCCCCCCu) >> 2u);
				bits = ((bits & 0x0F0F0F0Fu) << 4u) | ((bits & 0xF0F0F0F0u) >> 4u);
				bits = ((bits & 0x00FF00FFu) << 8u) | ((bits & 0xFF00FF00u) >> 8u);
				return float(bits) * 2.3283064365386963e-10; // / 0x100000000
			}

			// Hammersley sequence
			vec2 hammersley(uint i, uint N) {
				return vec2(float(i) / float(N), radicalInverse_VdC(i));
			}

			// GGX VNDF importance sampling (Eric Heitz 2018)
			// "Sampling the GGX Distribution of Visible Normals"
			// https://jcgt.org/published/0007/04/01/
			vec3 importanceSampleGGX_VNDF(vec2 Xi, vec3 V, float roughness) {
				float alpha = roughness * roughness;

				// Section 4.1: Orthonormal basis
				vec3 T1 = vec3(1.0, 0.0, 0.0);
				vec3 T2 = cross(V, T1);

				// Section 4.2: Parameterization of projected area
				float r = sqrt(Xi.x);
				float phi = 2.0 * PI * Xi.y;
				float t1 = r * cos(phi);
				float t2 = r * sin(phi);
				float s = 0.5 * (1.0 + V.z);
				t2 = (1.0 - s) * sqrt(1.0 - t1 * t1) + s * t2;

				// Section 4.3: Reprojection onto hemisphere
				vec3 Nh = t1 * T1 + t2 * T2 + sqrt(max(0.0, 1.0 - t1 * t1 - t2 * t2)) * V;

				// Section 3.4: Transform back to ellipsoid configuration
				return normalize(vec3(alpha * Nh.x, alpha * Nh.y, max(0.0, Nh.z)));
			}

			void main() {
				vec3 N = normalize(vOutputDirection);
				vec3 V = N; // Assume view direction equals normal for pre-filtering

				vec3 prefilteredColor = vec3(0.0);
				float totalWeight = 0.0;

				// For very low roughness, just sample the environment directly
				if (roughness < 0.001) {
					gl_FragColor = vec4(bilinearCubeUV(envMap, N, mipInt), 1.0);
					return;
				}

				// Tangent space basis for VNDF sampling
				vec3 up = abs(N.z) < 0.999 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0);
				vec3 tangent = normalize(cross(up, N));
				vec3 bitangent = cross(N, tangent);

				for(uint i = 0u; i < uint(GGX_SAMPLES); i++) {
					vec2 Xi = hammersley(i, uint(GGX_SAMPLES));

					// For PMREM, V = N, so in tangent space V is always (0, 0, 1)
					vec3 H_tangent = importanceSampleGGX_VNDF(Xi, vec3(0.0, 0.0, 1.0), roughness);

					// Transform H back to world space
					vec3 H = normalize(tangent * H_tangent.x + bitangent * H_tangent.y + N * H_tangent.z);
					vec3 L = normalize(2.0 * dot(V, H) * H - V);

					float NdotL = max(dot(N, L), 0.0);

					if(NdotL > 0.0) {
						// Sample environment at fixed mip level
						// VNDF importance sampling handles the distribution filtering
						vec3 sampleColor = bilinearCubeUV(envMap, L, mipInt);

						// Weight by NdotL for the split-sum approximation
						// VNDF PDF naturally accounts for the visible microfacet distribution
						prefilteredColor += sampleColor * NdotL;
						totalWeight += NdotL;
					}
				}

				if (totalWeight > 0.0) {
					prefilteredColor = prefilteredColor / totalWeight;
				}

				gl_FragColor = vec4(prefilteredColor, 1.0);
			}
		`,blending:Ii,depthTest:!1,depthWrite:!1})}function Z1(t,e,n){const i=new Float32Array(Es),s=new te(0,1,0);return new fi({name:"SphericalGaussianBlur",defines:{n:Es,CUBEUV_TEXEL_WIDTH:1/e,CUBEUV_TEXEL_HEIGHT:1/n,CUBEUV_MAX_MIP:`${t}.0`},uniforms:{envMap:{value:null},samples:{value:1},weights:{value:i},latitudinal:{value:!1},dTheta:{value:0},mipInt:{value:0},poleAxis:{value:s}},vertexShader:ja(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;
			uniform int samples;
			uniform float weights[ n ];
			uniform bool latitudinal;
			uniform float dTheta;
			uniform float mipInt;
			uniform vec3 poleAxis;

			#define ENVMAP_TYPE_CUBE_UV
			#include <cube_uv_reflection_fragment>

			vec3 getSample( float theta, vec3 axis ) {

				float cosTheta = cos( theta );
				// Rodrigues' axis-angle rotation
				vec3 sampleDirection = vOutputDirection * cosTheta
					+ cross( axis, vOutputDirection ) * sin( theta )
					+ axis * dot( axis, vOutputDirection ) * ( 1.0 - cosTheta );

				return bilinearCubeUV( envMap, sampleDirection, mipInt );

			}

			void main() {

				vec3 axis = latitudinal ? poleAxis : cross( poleAxis, vOutputDirection );

				if ( all( equal( axis, vec3( 0.0 ) ) ) ) {

					axis = vec3( vOutputDirection.z, 0.0, - vOutputDirection.x );

				}

				axis = normalize( axis );

				gl_FragColor = vec4( 0.0, 0.0, 0.0, 1.0 );
				gl_FragColor.rgb += weights[ 0 ] * getSample( 0.0, axis );

				for ( int i = 1; i < n; i++ ) {

					if ( i >= samples ) {

						break;

					}

					float theta = dTheta * float( i );
					gl_FragColor.rgb += weights[ i ] * getSample( -1.0 * theta, axis );
					gl_FragColor.rgb += weights[ i ] * getSample( theta, axis );

				}

			}
		`,blending:Ii,depthTest:!1,depthWrite:!1})}function th(){return new fi({name:"EquirectangularToCubeUV",uniforms:{envMap:{value:null}},vertexShader:ja(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			varying vec3 vOutputDirection;

			uniform sampler2D envMap;

			#include <common>

			void main() {

				vec3 outputDirection = normalize( vOutputDirection );
				vec2 uv = equirectUv( outputDirection );

				gl_FragColor = vec4( texture2D ( envMap, uv ).rgb, 1.0 );

			}
		`,blending:Ii,depthTest:!1,depthWrite:!1})}function nh(){return new fi({name:"CubemapToCubeUV",uniforms:{envMap:{value:null},flipEnvMap:{value:-1}},vertexShader:ja(),fragmentShader:`

			precision mediump float;
			precision mediump int;

			uniform float flipEnvMap;

			varying vec3 vOutputDirection;

			uniform samplerCube envMap;

			void main() {

				gl_FragColor = textureCube( envMap, vec3( flipEnvMap * vOutputDirection.x, vOutputDirection.yz ) );

			}
		`,blending:Ii,depthTest:!1,depthWrite:!1})}function ja(){return`

		precision mediump float;
		precision mediump int;

		attribute float faceIndex;

		varying vec3 vOutputDirection;

		// RH coordinate system; PMREM face-indexing convention
		vec3 getDirection( vec2 uv, float face ) {

			uv = 2.0 * uv - 1.0;

			vec3 direction = vec3( uv, 1.0 );

			if ( face == 0.0 ) {

				direction = direction.zyx; // ( 1, v, u ) pos x

			} else if ( face == 1.0 ) {

				direction = direction.xzy;
				direction.xz *= -1.0; // ( -u, 1, -v ) pos y

			} else if ( face == 2.0 ) {

				direction.x *= -1.0; // ( -u, v, 1 ) pos z

			} else if ( face == 3.0 ) {

				direction = direction.zyx;
				direction.xz *= -1.0; // ( -1, v, -u ) neg x

			} else if ( face == 4.0 ) {

				direction = direction.xzy;
				direction.xy *= -1.0; // ( -u, -1, v ) neg y

			} else if ( face == 5.0 ) {

				direction.z *= -1.0; // ( u, v, -1 ) neg z

			}

			return direction;

		}

		void main() {

			vOutputDirection = getDirection( uv, faceIndex );
			gl_Position = vec4( position, 1.0 );

		}
	`}class Hm extends ci{constructor(e=1,n={}){super(e,e,n),this.isWebGLCubeRenderTarget=!0;const i={width:e,height:e,depth:1},s=[i,i,i,i,i,i];this.texture=new Fm(s),this._setTextureOptions(n),this.texture.isRenderTargetTexture=!0}fromEquirectangularTexture(e,n){this.texture.type=n.type,this.texture.colorSpace=n.colorSpace,this.texture.generateMipmaps=n.generateMipmaps,this.texture.minFilter=n.minFilter,this.texture.magFilter=n.magFilter;const i={uniforms:{tEquirect:{value:null}},vertexShader:`

				varying vec3 vWorldDirection;

				vec3 transformDirection( in vec3 dir, in mat4 matrix ) {

					return normalize( ( matrix * vec4( dir, 0.0 ) ).xyz );

				}

				void main() {

					vWorldDirection = transformDirection( position, modelMatrix );

					#include <begin_vertex>
					#include <project_vertex>

				}
			`,fragmentShader:`

				uniform sampler2D tEquirect;

				varying vec3 vWorldDirection;

				#include <common>

				void main() {

					vec3 direction = normalize( vWorldDirection );

					vec2 sampleUV = equirectUv( direction );

					gl_FragColor = texture2D( tEquirect, sampleUV );

				}
			`},s=new Eo(5,5,5),r=new fi({name:"CubemapFromEquirect",uniforms:Mr(i.uniforms),vertexShader:i.vertexShader,fragmentShader:i.fragmentShader,side:xn,blending:Ii});r.uniforms.tEquirect.value=n;const o=new Jt(s,r),a=n.minFilter;return n.minFilter===As&&(n.minFilter=ln),new iy(1,10,this).update(e,o),n.minFilter=a,o.geometry.dispose(),o.material.dispose(),this}clear(e,n=!0,i=!0,s=!0){const r=e.getRenderTarget();for(let o=0;o<6;o++)e.setRenderTarget(this,o),e.clear(n,i,s);e.setRenderTarget(r)}}function J1(t){let e=new WeakMap,n=new WeakMap,i=null;function s(d,p=!1){return d==null?null:p?o(d):r(d)}function r(d){if(d&&d.isTexture){const p=d.mapping;if(p===vl||p===xl)if(e.has(d)){const g=e.get(d).texture;return a(g,d.mapping)}else{const g=d.image;if(g&&g.height>0){const M=new Hm(g.height);return M.fromEquirectangularTexture(t,d),e.set(d,M),d.addEventListener("dispose",c),a(M.texture,d.mapping)}else return null}}return d}function o(d){if(d&&d.isTexture){const p=d.mapping,g=p===vl||p===xl,M=p===Ls||p===xr;if(g||M){let _=n.get(d);const m=_!==void 0?_.texture.pmremVersion:0;if(d.isRenderTargetTexture&&d.pmremVersion!==m)return i===null&&(i=new Qf(t)),_=g?i.fromEquirectangular(d,_):i.fromCubemap(d,_),_.texture.pmremVersion=d.pmremVersion,n.set(d,_),_.texture;if(_!==void 0)return _.texture;{const v=d.image;return g&&v&&v.height>0||M&&v&&l(v)?(i===null&&(i=new Qf(t)),_=g?i.fromEquirectangular(d):i.fromCubemap(d),_.texture.pmremVersion=d.pmremVersion,n.set(d,_),d.addEventListener("dispose",u),_.texture):null}}}return d}function a(d,p){return p===vl?d.mapping=Ls:p===xl&&(d.mapping=xr),d}function l(d){let p=0;const g=6;for(let M=0;M<g;M++)d[M]!==void 0&&p++;return p===g}function c(d){const p=d.target;p.removeEventListener("dispose",c);const g=e.get(p);g!==void 0&&(e.delete(p),g.dispose())}function u(d){const p=d.target;p.removeEventListener("dispose",u);const g=n.get(p);g!==void 0&&(n.delete(p),g.dispose())}function f(){e=new WeakMap,n=new WeakMap,i!==null&&(i.dispose(),i=null)}return{get:s,dispose:f}}function Q1(t){const e={};function n(i){if(e[i]!==void 0)return e[i];const s=t.getExtension(i);return e[i]=s,s}return{has:function(i){return n(i)!==null},init:function(){n("EXT_color_buffer_float"),n("WEBGL_clip_cull_distance"),n("OES_texture_float_linear"),n("EXT_color_buffer_half_float"),n("WEBGL_multisampled_render_to_texture"),n("WEBGL_render_shared_exponent")},get:function(i){const s=n(i);return s===null&&au("WebGLRenderer: "+i+" extension not supported."),s}}}function eE(t,e,n,i){const s={},r=new WeakMap;function o(f){const d=f.target;d.index!==null&&e.remove(d.index);for(const g in d.attributes)e.remove(d.attributes[g]);d.removeEventListener("dispose",o),delete s[d.id];const p=r.get(d);p&&(e.remove(p),r.delete(d)),i.releaseStatesOfGeometry(d),d.isInstancedBufferGeometry===!0&&delete d._maxInstanceCount,n.memory.geometries--}function a(f,d){return s[d.id]===!0||(d.addEventListener("dispose",o),s[d.id]=!0,n.memory.geometries++),d}function l(f){const d=f.attributes;for(const p in d)e.update(d[p],t.ARRAY_BUFFER)}function c(f){const d=[],p=f.index,g=f.attributes.position;let M=0;if(g===void 0)return;if(p!==null){const v=p.array;M=p.version;for(let w=0,b=v.length;w<b;w+=3){const L=v[w+0],C=v[w+1],T=v[w+2];d.push(L,C,C,T,T,L)}}else{const v=g.array;M=g.version;for(let w=0,b=v.length/3-1;w<b;w+=3){const L=w+0,C=w+1,T=w+2;d.push(L,C,C,T,T,L)}}const _=new(g.count>=65535?Um:Nm)(d,1);_.version=M;const m=r.get(f);m&&e.remove(m),r.set(f,_)}function u(f){const d=r.get(f);if(d){const p=f.index;p!==null&&d.version<p.version&&c(f)}else c(f);return r.get(f)}return{get:a,update:l,getWireframeAttribute:u}}function tE(t,e,n){let i;function s(f){i=f}let r,o;function a(f){r=f.type,o=f.bytesPerElement}function l(f,d){t.drawElements(i,d,r,f*o),n.update(d,i,1)}function c(f,d,p){p!==0&&(t.drawElementsInstanced(i,d,r,f*o,p),n.update(d,i,p))}function u(f,d,p){if(p===0)return;e.get("WEBGL_multi_draw").multiDrawElementsWEBGL(i,d,0,r,f,0,p);let M=0;for(let _=0;_<p;_++)M+=d[_];n.update(M,i,1)}this.setMode=s,this.setIndex=a,this.render=l,this.renderInstances=c,this.renderMultiDraw=u}function nE(t){const e={geometries:0,textures:0},n={frame:0,calls:0,triangles:0,points:0,lines:0};function i(r,o,a){switch(n.calls++,o){case t.TRIANGLES:n.triangles+=a*(r/3);break;case t.LINES:n.lines+=a*(r/2);break;case t.LINE_STRIP:n.lines+=a*(r-1);break;case t.LINE_LOOP:n.lines+=a*r;break;case t.POINTS:n.points+=a*r;break;default:gt("WebGLInfo: Unknown draw mode:",o);break}}function s(){n.calls=0,n.triangles=0,n.points=0,n.lines=0}return{memory:e,render:n,programs:null,autoReset:!0,reset:s,update:i}}function iE(t,e,n){const i=new WeakMap,s=new Bt;function r(o,a,l){const c=o.morphTargetInfluences,u=a.morphAttributes.position||a.morphAttributes.normal||a.morphAttributes.color,f=u!==void 0?u.length:0;let d=i.get(a);if(d===void 0||d.count!==f){let V=function(){x.dispose(),i.delete(a),a.removeEventListener("dispose",V)};var p=V;d!==void 0&&d.texture.dispose();const g=a.morphAttributes.position!==void 0,M=a.morphAttributes.normal!==void 0,_=a.morphAttributes.color!==void 0,m=a.morphAttributes.position||[],v=a.morphAttributes.normal||[],w=a.morphAttributes.color||[];let b=0;g===!0&&(b=1),M===!0&&(b=2),_===!0&&(b=3);let L=a.attributes.position.count*b,C=1;L>e.maxTextureSize&&(C=Math.ceil(L/e.maxTextureSize),L=e.maxTextureSize);const T=new Float32Array(L*C*4*f),x=new Im(T,L,C,f);x.type=ri,x.needsUpdate=!0;const E=b*4;for(let D=0;D<f;D++){const F=m[D],Z=v[D],ee=w[D],G=L*C*4*D;for(let q=0;q<F.count;q++){const k=q*E;g===!0&&(s.fromBufferAttribute(F,q),T[G+k+0]=s.x,T[G+k+1]=s.y,T[G+k+2]=s.z,T[G+k+3]=0),M===!0&&(s.fromBufferAttribute(Z,q),T[G+k+4]=s.x,T[G+k+5]=s.y,T[G+k+6]=s.z,T[G+k+7]=0),_===!0&&(s.fromBufferAttribute(ee,q),T[G+k+8]=s.x,T[G+k+9]=s.y,T[G+k+10]=s.z,T[G+k+11]=ee.itemSize===4?s.w:1)}}d={count:f,texture:x,size:new xt(L,C)},i.set(a,d),a.addEventListener("dispose",V)}if(o.isInstancedMesh===!0&&o.morphTexture!==null)l.getUniforms().setValue(t,"morphTexture",o.morphTexture,n);else{let g=0;for(let _=0;_<c.length;_++)g+=c[_];const M=a.morphTargetsRelative?1:1-g;l.getUniforms().setValue(t,"morphTargetBaseInfluence",M),l.getUniforms().setValue(t,"morphTargetInfluences",c)}l.getUniforms().setValue(t,"morphTargetsTexture",d.texture,n),l.getUniforms().setValue(t,"morphTargetsTextureSize",d.size)}return{update:r}}function sE(t,e,n,i,s){let r=new WeakMap;function o(c){const u=s.render.frame,f=c.geometry,d=e.get(c,f);if(r.get(d)!==u&&(e.update(d),r.set(d,u)),c.isInstancedMesh&&(c.hasEventListener("dispose",l)===!1&&c.addEventListener("dispose",l),r.get(c)!==u&&(n.update(c.instanceMatrix,t.ARRAY_BUFFER),c.instanceColor!==null&&n.update(c.instanceColor,t.ARRAY_BUFFER),r.set(c,u))),c.isSkinnedMesh){const p=c.skeleton;r.get(p)!==u&&(p.update(),r.set(p,u))}return d}function a(){r=new WeakMap}function l(c){const u=c.target;u.removeEventListener("dispose",l),i.releaseStatesOfObject(u),n.remove(u.instanceMatrix),u.instanceColor!==null&&n.remove(u.instanceColor)}return{update:o,dispose:a}}const rE={[mm]:"LINEAR_TONE_MAPPING",[gm]:"REINHARD_TONE_MAPPING",[_m]:"CINEON_TONE_MAPPING",[vm]:"ACES_FILMIC_TONE_MAPPING",[Sm]:"AGX_TONE_MAPPING",[Mm]:"NEUTRAL_TONE_MAPPING",[xm]:"CUSTOM_TONE_MAPPING"};function oE(t,e,n,i,s){const r=new ci(e,n,{type:t,depthBuffer:i,stencilBuffer:s,depthTexture:i?new Sr(e,n):void 0}),o=new ci(e,n,{type:Fi,depthBuffer:!1,stencilBuffer:!1}),a=new $n;a.setAttribute("position",new vn([-1,3,0,-1,-1,0,3,-1,0],3)),a.setAttribute("uv",new vn([0,2,0,0,2,0],2));const l=new jM({uniforms:{tDiffuse:{value:null}},vertexShader:`
			precision highp float;

			uniform mat4 modelViewMatrix;
			uniform mat4 projectionMatrix;

			attribute vec3 position;
			attribute vec2 uv;

			varying vec2 vUv;

			void main() {
				vUv = uv;
				gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );
			}`,fragmentShader:`
			precision highp float;

			uniform sampler2D tDiffuse;

			varying vec2 vUv;

			#include <tonemapping_pars_fragment>
			#include <colorspace_pars_fragment>

			void main() {
				gl_FragColor = texture2D( tDiffuse, vUv );

				#ifdef LINEAR_TONE_MAPPING
					gl_FragColor.rgb = LinearToneMapping( gl_FragColor.rgb );
				#elif defined( REINHARD_TONE_MAPPING )
					gl_FragColor.rgb = ReinhardToneMapping( gl_FragColor.rgb );
				#elif defined( CINEON_TONE_MAPPING )
					gl_FragColor.rgb = CineonToneMapping( gl_FragColor.rgb );
				#elif defined( ACES_FILMIC_TONE_MAPPING )
					gl_FragColor.rgb = ACESFilmicToneMapping( gl_FragColor.rgb );
				#elif defined( AGX_TONE_MAPPING )
					gl_FragColor.rgb = AgXToneMapping( gl_FragColor.rgb );
				#elif defined( NEUTRAL_TONE_MAPPING )
					gl_FragColor.rgb = NeutralToneMapping( gl_FragColor.rgb );
				#elif defined( CUSTOM_TONE_MAPPING )
					gl_FragColor.rgb = CustomToneMapping( gl_FragColor.rgb );
				#endif

				#ifdef SRGB_TRANSFER
					gl_FragColor = sRGBTransferOETF( gl_FragColor );
				#endif
			}`,depthTest:!1,depthWrite:!1}),c=new Jt(a,l),u=new qu(-1,1,1,-1,0,1);let f=null,d=null,p=!1,g,M=null,_=[],m=!1;this.setSize=function(v,w){r.setSize(v,w),o.setSize(v,w);for(let b=0;b<_.length;b++){const L=_[b];L.setSize&&L.setSize(v,w)}},this.setEffects=function(v){_=v,m=_.length>0&&_[0].isRenderPass===!0;const w=r.width,b=r.height;for(let L=0;L<_.length;L++){const C=_[L];C.setSize&&C.setSize(w,b)}},this.begin=function(v,w){if(p||v.toneMapping===li&&_.length===0)return!1;if(M=w,w!==null){const b=w.width,L=w.height;(r.width!==b||r.height!==L)&&this.setSize(b,L)}return m===!1&&v.setRenderTarget(r),g=v.toneMapping,v.toneMapping=li,!0},this.hasRenderPass=function(){return m},this.end=function(v,w){v.toneMapping=g,p=!0;let b=r,L=o;for(let C=0;C<_.length;C++){const T=_[C];if(T.enabled!==!1&&(T.render(v,L,b,w),T.needsSwap!==!1)){const x=b;b=L,L=x}}if(f!==v.outputColorSpace||d!==v.toneMapping){f=v.outputColorSpace,d=v.toneMapping,l.defines={},ht.getTransfer(f)===Tt&&(l.defines.SRGB_TRANSFER="");const C=rE[d];C&&(l.defines[C]=""),l.needsUpdate=!0}l.uniforms.tDiffuse.value=b.texture,v.setRenderTarget(M),v.render(c,u),M=null,p=!1},this.isCompositing=function(){return p},this.dispose=function(){r.depthTexture&&r.depthTexture.dispose(),r.dispose(),o.dispose(),a.dispose(),l.dispose()}}const Wm=new _n,lu=new Sr(1,1),$m=new Im,Xm=new TM,qm=new Fm,ih=[],sh=[],rh=new Float32Array(16),oh=new Float32Array(9),ah=new Float32Array(4);function wr(t,e,n){const i=t[0];if(i<=0||i>0)return t;const s=e*n;let r=ih[s];if(r===void 0&&(r=new Float32Array(s),ih[s]=r),e!==0){i.toArray(r,0);for(let o=1,a=0;o!==e;++o)a+=n,t[o].toArray(r,a)}return r}function Yt(t,e){if(t.length!==e.length)return!1;for(let n=0,i=t.length;n<i;n++)if(t[n]!==e[n])return!1;return!0}function jt(t,e){for(let n=0,i=e.length;n<i;n++)t[n]=e[n]}function Ka(t,e){let n=sh[e];n===void 0&&(n=new Int32Array(e),sh[e]=n);for(let i=0;i!==e;++i)n[i]=t.allocateTextureUnit();return n}function aE(t,e){const n=this.cache;n[0]!==e&&(t.uniform1f(this.addr,e),n[0]=e)}function lE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y)&&(t.uniform2f(this.addr,e.x,e.y),n[0]=e.x,n[1]=e.y);else{if(Yt(n,e))return;t.uniform2fv(this.addr,e),jt(n,e)}}function cE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z)&&(t.uniform3f(this.addr,e.x,e.y,e.z),n[0]=e.x,n[1]=e.y,n[2]=e.z);else if(e.r!==void 0)(n[0]!==e.r||n[1]!==e.g||n[2]!==e.b)&&(t.uniform3f(this.addr,e.r,e.g,e.b),n[0]=e.r,n[1]=e.g,n[2]=e.b);else{if(Yt(n,e))return;t.uniform3fv(this.addr,e),jt(n,e)}}function uE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z||n[3]!==e.w)&&(t.uniform4f(this.addr,e.x,e.y,e.z,e.w),n[0]=e.x,n[1]=e.y,n[2]=e.z,n[3]=e.w);else{if(Yt(n,e))return;t.uniform4fv(this.addr,e),jt(n,e)}}function dE(t,e){const n=this.cache,i=e.elements;if(i===void 0){if(Yt(n,e))return;t.uniformMatrix2fv(this.addr,!1,e),jt(n,e)}else{if(Yt(n,i))return;ah.set(i),t.uniformMatrix2fv(this.addr,!1,ah),jt(n,i)}}function fE(t,e){const n=this.cache,i=e.elements;if(i===void 0){if(Yt(n,e))return;t.uniformMatrix3fv(this.addr,!1,e),jt(n,e)}else{if(Yt(n,i))return;oh.set(i),t.uniformMatrix3fv(this.addr,!1,oh),jt(n,i)}}function hE(t,e){const n=this.cache,i=e.elements;if(i===void 0){if(Yt(n,e))return;t.uniformMatrix4fv(this.addr,!1,e),jt(n,e)}else{if(Yt(n,i))return;rh.set(i),t.uniformMatrix4fv(this.addr,!1,rh),jt(n,i)}}function pE(t,e){const n=this.cache;n[0]!==e&&(t.uniform1i(this.addr,e),n[0]=e)}function mE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y)&&(t.uniform2i(this.addr,e.x,e.y),n[0]=e.x,n[1]=e.y);else{if(Yt(n,e))return;t.uniform2iv(this.addr,e),jt(n,e)}}function gE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z)&&(t.uniform3i(this.addr,e.x,e.y,e.z),n[0]=e.x,n[1]=e.y,n[2]=e.z);else{if(Yt(n,e))return;t.uniform3iv(this.addr,e),jt(n,e)}}function _E(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z||n[3]!==e.w)&&(t.uniform4i(this.addr,e.x,e.y,e.z,e.w),n[0]=e.x,n[1]=e.y,n[2]=e.z,n[3]=e.w);else{if(Yt(n,e))return;t.uniform4iv(this.addr,e),jt(n,e)}}function vE(t,e){const n=this.cache;n[0]!==e&&(t.uniform1ui(this.addr,e),n[0]=e)}function xE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y)&&(t.uniform2ui(this.addr,e.x,e.y),n[0]=e.x,n[1]=e.y);else{if(Yt(n,e))return;t.uniform2uiv(this.addr,e),jt(n,e)}}function SE(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z)&&(t.uniform3ui(this.addr,e.x,e.y,e.z),n[0]=e.x,n[1]=e.y,n[2]=e.z);else{if(Yt(n,e))return;t.uniform3uiv(this.addr,e),jt(n,e)}}function ME(t,e){const n=this.cache;if(e.x!==void 0)(n[0]!==e.x||n[1]!==e.y||n[2]!==e.z||n[3]!==e.w)&&(t.uniform4ui(this.addr,e.x,e.y,e.z,e.w),n[0]=e.x,n[1]=e.y,n[2]=e.z,n[3]=e.w);else{if(Yt(n,e))return;t.uniform4uiv(this.addr,e),jt(n,e)}}function yE(t,e,n){const i=this.cache,s=n.allocateTextureUnit();i[0]!==s&&(t.uniform1i(this.addr,s),i[0]=s);let r;this.type===t.SAMPLER_2D_SHADOW?(lu.compareFunction=n.isReversedDepthBuffer()?Gu:zu,r=lu):r=Wm,n.setTexture2D(e||r,s)}function bE(t,e,n){const i=this.cache,s=n.allocateTextureUnit();i[0]!==s&&(t.uniform1i(this.addr,s),i[0]=s),n.setTexture3D(e||Xm,s)}function EE(t,e,n){const i=this.cache,s=n.allocateTextureUnit();i[0]!==s&&(t.uniform1i(this.addr,s),i[0]=s),n.setTextureCube(e||qm,s)}function TE(t,e,n){const i=this.cache,s=n.allocateTextureUnit();i[0]!==s&&(t.uniform1i(this.addr,s),i[0]=s),n.setTexture2DArray(e||$m,s)}function AE(t){switch(t){case 5126:return aE;case 35664:return lE;case 35665:return cE;case 35666:return uE;case 35674:return dE;case 35675:return fE;case 35676:return hE;case 5124:case 35670:return pE;case 35667:case 35671:return mE;case 35668:case 35672:return gE;case 35669:case 35673:return _E;case 5125:return vE;case 36294:return xE;case 36295:return SE;case 36296:return ME;case 35678:case 36198:case 36298:case 36306:case 35682:return yE;case 35679:case 36299:case 36307:return bE;case 35680:case 36300:case 36308:case 36293:return EE;case 36289:case 36303:case 36311:case 36292:return TE}}function wE(t,e){t.uniform1fv(this.addr,e)}function CE(t,e){const n=wr(e,this.size,2);t.uniform2fv(this.addr,n)}function RE(t,e){const n=wr(e,this.size,3);t.uniform3fv(this.addr,n)}function PE(t,e){const n=wr(e,this.size,4);t.uniform4fv(this.addr,n)}function IE(t,e){const n=wr(e,this.size,4);t.uniformMatrix2fv(this.addr,!1,n)}function LE(t,e){const n=wr(e,this.size,9);t.uniformMatrix3fv(this.addr,!1,n)}function DE(t,e){const n=wr(e,this.size,16);t.uniformMatrix4fv(this.addr,!1,n)}function NE(t,e){t.uniform1iv(this.addr,e)}function UE(t,e){t.uniform2iv(this.addr,e)}function FE(t,e){t.uniform3iv(this.addr,e)}function OE(t,e){t.uniform4iv(this.addr,e)}function BE(t,e){t.uniform1uiv(this.addr,e)}function kE(t,e){t.uniform2uiv(this.addr,e)}function VE(t,e){t.uniform3uiv(this.addr,e)}function zE(t,e){t.uniform4uiv(this.addr,e)}function GE(t,e,n){const i=this.cache,s=e.length,r=Ka(n,s);Yt(i,r)||(t.uniform1iv(this.addr,r),jt(i,r));let o;this.type===t.SAMPLER_2D_SHADOW?o=lu:o=Wm;for(let a=0;a!==s;++a)n.setTexture2D(e[a]||o,r[a])}function HE(t,e,n){const i=this.cache,s=e.length,r=Ka(n,s);Yt(i,r)||(t.uniform1iv(this.addr,r),jt(i,r));for(let o=0;o!==s;++o)n.setTexture3D(e[o]||Xm,r[o])}function WE(t,e,n){const i=this.cache,s=e.length,r=Ka(n,s);Yt(i,r)||(t.uniform1iv(this.addr,r),jt(i,r));for(let o=0;o!==s;++o)n.setTextureCube(e[o]||qm,r[o])}function $E(t,e,n){const i=this.cache,s=e.length,r=Ka(n,s);Yt(i,r)||(t.uniform1iv(this.addr,r),jt(i,r));for(let o=0;o!==s;++o)n.setTexture2DArray(e[o]||$m,r[o])}function XE(t){switch(t){case 5126:return wE;case 35664:return CE;case 35665:return RE;case 35666:return PE;case 35674:return IE;case 35675:return LE;case 35676:return DE;case 5124:case 35670:return NE;case 35667:case 35671:return UE;case 35668:case 35672:return FE;case 35669:case 35673:return OE;case 5125:return BE;case 36294:return kE;case 36295:return VE;case 36296:return zE;case 35678:case 36198:case 36298:case 36306:case 35682:return GE;case 35679:case 36299:case 36307:return HE;case 35680:case 36300:case 36308:case 36293:return WE;case 36289:case 36303:case 36311:case 36292:return $E}}class qE{constructor(e,n,i){this.id=e,this.addr=i,this.cache=[],this.type=n.type,this.setValue=AE(n.type)}}class YE{constructor(e,n,i){this.id=e,this.addr=i,this.cache=[],this.type=n.type,this.size=n.size,this.setValue=XE(n.type)}}class jE{constructor(e){this.id=e,this.seq=[],this.map={}}setValue(e,n,i){const s=this.seq;for(let r=0,o=s.length;r!==o;++r){const a=s[r];a.setValue(e,n[a.id],i)}}}const jl=/(\w+)(\])?(\[|\.)?/g;function lh(t,e){t.seq.push(e),t.map[e.id]=e}function KE(t,e,n){const i=t.name,s=i.length;for(jl.lastIndex=0;;){const r=jl.exec(i),o=jl.lastIndex;let a=r[1];const l=r[2]==="]",c=r[3];if(l&&(a=a|0),c===void 0||c==="["&&o+2===s){lh(n,c===void 0?new qE(a,t,e):new YE(a,t,e));break}else{let f=n.map[a];f===void 0&&(f=new jE(a),lh(n,f)),n=f}}}class ca{constructor(e,n){this.seq=[],this.map={};const i=e.getProgramParameter(n,e.ACTIVE_UNIFORMS);for(let o=0;o<i;++o){const a=e.getActiveUniform(n,o),l=e.getUniformLocation(n,a.name);KE(a,l,this)}const s=[],r=[];for(const o of this.seq)o.type===e.SAMPLER_2D_SHADOW||o.type===e.SAMPLER_CUBE_SHADOW||o.type===e.SAMPLER_2D_ARRAY_SHADOW?s.push(o):r.push(o);s.length>0&&(this.seq=s.concat(r))}setValue(e,n,i,s){const r=this.map[n];r!==void 0&&r.setValue(e,i,s)}setOptional(e,n,i){const s=n[i];s!==void 0&&this.setValue(e,i,s)}static upload(e,n,i,s){for(let r=0,o=n.length;r!==o;++r){const a=n[r],l=i[a.id];l.needsUpdate!==!1&&a.setValue(e,l.value,s)}}static seqWithValue(e,n){const i=[];for(let s=0,r=e.length;s!==r;++s){const o=e[s];o.id in n&&i.push(o)}return i}}function ch(t,e,n){const i=t.createShader(e);return t.shaderSource(i,n),t.compileShader(i),i}const ZE=37297;let JE=0;function QE(t,e){const n=t.split(`
`),i=[],s=Math.max(e-6,0),r=Math.min(e+6,n.length);for(let o=s;o<r;o++){const a=o+1;i.push(`${a===e?">":" "} ${a}: ${n[o]}`)}return i.join(`
`)}const uh=new ot;function eT(t){ht._getMatrix(uh,ht.workingColorSpace,t);const e=`mat3( ${uh.elements.map(n=>n.toFixed(4))} )`;switch(ht.getTransfer(t)){case ba:return[e,"LinearTransferOETF"];case Tt:return[e,"sRGBTransferOETF"];default:return tt("WebGLProgram: Unsupported color space: ",t),[e,"LinearTransferOETF"]}}function dh(t,e,n){const i=t.getShaderParameter(e,t.COMPILE_STATUS),r=(t.getShaderInfoLog(e)||"").trim();if(i&&r==="")return"";const o=/ERROR: 0:(\d+)/.exec(r);if(o){const a=parseInt(o[1]);return n.toUpperCase()+`

`+r+`

`+QE(t.getShaderSource(e),a)}else return r}function tT(t,e){const n=eT(e);return[`vec4 ${t}( vec4 value ) {`,`	return ${n[1]}( vec4( value.rgb * ${n[0]}, value.a ) );`,"}"].join(`
`)}const nT={[mm]:"Linear",[gm]:"Reinhard",[_m]:"Cineon",[vm]:"ACESFilmic",[Sm]:"AgX",[Mm]:"Neutral",[xm]:"Custom"};function iT(t,e){const n=nT[e];return n===void 0?(tt("WebGLProgram: Unsupported toneMapping:",e),"vec3 "+t+"( vec3 color ) { return LinearToneMapping( color ); }"):"vec3 "+t+"( vec3 color ) { return "+n+"ToneMapping( color ); }"}const Jo=new te;function sT(){ht.getLuminanceCoefficients(Jo);const t=Jo.x.toFixed(4),e=Jo.y.toFixed(4),n=Jo.z.toFixed(4);return["float luminance( const in vec3 rgb ) {",`	const vec3 weights = vec3( ${t}, ${e}, ${n} );`,"	return dot( weights, rgb );","}"].join(`
`)}function rT(t){return[t.extensionClipCullDistance?"#extension GL_ANGLE_clip_cull_distance : require":"",t.extensionMultiDraw?"#extension GL_ANGLE_multi_draw : require":""].filter(Wr).join(`
`)}function oT(t){const e=[];for(const n in t){const i=t[n];i!==!1&&e.push("#define "+n+" "+i)}return e.join(`
`)}function aT(t,e){const n={},i=t.getProgramParameter(e,t.ACTIVE_ATTRIBUTES);for(let s=0;s<i;s++){const r=t.getActiveAttrib(e,s),o=r.name;let a=1;r.type===t.FLOAT_MAT2&&(a=2),r.type===t.FLOAT_MAT3&&(a=3),r.type===t.FLOAT_MAT4&&(a=4),n[o]={type:r.type,location:t.getAttribLocation(e,o),locationSize:a}}return n}function Wr(t){return t!==""}function fh(t,e){const n=e.numSpotLightShadows+e.numSpotLightMaps-e.numSpotLightShadowsWithMaps;return t.replace(/NUM_DIR_LIGHTS/g,e.numDirLights).replace(/NUM_SPOT_LIGHTS/g,e.numSpotLights).replace(/NUM_SPOT_LIGHT_MAPS/g,e.numSpotLightMaps).replace(/NUM_SPOT_LIGHT_COORDS/g,n).replace(/NUM_RECT_AREA_LIGHTS/g,e.numRectAreaLights).replace(/NUM_POINT_LIGHTS/g,e.numPointLights).replace(/NUM_HEMI_LIGHTS/g,e.numHemiLights).replace(/NUM_DIR_LIGHT_SHADOWS/g,e.numDirLightShadows).replace(/NUM_SPOT_LIGHT_SHADOWS_WITH_MAPS/g,e.numSpotLightShadowsWithMaps).replace(/NUM_SPOT_LIGHT_SHADOWS/g,e.numSpotLightShadows).replace(/NUM_POINT_LIGHT_SHADOWS/g,e.numPointLightShadows)}function hh(t,e){return t.replace(/NUM_CLIPPING_PLANES/g,e.numClippingPlanes).replace(/UNION_CLIPPING_PLANES/g,e.numClippingPlanes-e.numClipIntersection)}const lT=/^[ \t]*#include +<([\w\d./]+)>/gm;function cu(t){return t.replace(lT,uT)}const cT=new Map;function uT(t,e){let n=ut[e];if(n===void 0){const i=cT.get(e);if(i!==void 0)n=ut[i],tt('WebGLRenderer: Shader chunk "%s" has been deprecated. Use "%s" instead.',e,i);else throw new Error("Can not resolve #include <"+e+">")}return cu(n)}const dT=/#pragma unroll_loop_start\s+for\s*\(\s*int\s+i\s*=\s*(\d+)\s*;\s*i\s*<\s*(\d+)\s*;\s*i\s*\+\+\s*\)\s*{([\s\S]+?)}\s+#pragma unroll_loop_end/g;function ph(t){return t.replace(dT,fT)}function fT(t,e,n,i){let s="";for(let r=parseInt(e);r<parseInt(n);r++)s+=i.replace(/\[\s*i\s*\]/g,"[ "+r+" ]").replace(/UNROLLED_LOOP_INDEX/g,r);return s}function mh(t){let e=`precision ${t.precision} float;
	precision ${t.precision} int;
	precision ${t.precision} sampler2D;
	precision ${t.precision} samplerCube;
	precision ${t.precision} sampler3D;
	precision ${t.precision} sampler2DArray;
	precision ${t.precision} sampler2DShadow;
	precision ${t.precision} samplerCubeShadow;
	precision ${t.precision} sampler2DArrayShadow;
	precision ${t.precision} isampler2D;
	precision ${t.precision} isampler3D;
	precision ${t.precision} isamplerCube;
	precision ${t.precision} isampler2DArray;
	precision ${t.precision} usampler2D;
	precision ${t.precision} usampler3D;
	precision ${t.precision} usamplerCube;
	precision ${t.precision} usampler2DArray;
	`;return t.precision==="highp"?e+=`
#define HIGH_PRECISION`:t.precision==="mediump"?e+=`
#define MEDIUM_PRECISION`:t.precision==="lowp"&&(e+=`
#define LOW_PRECISION`),e}const hT={[sa]:"SHADOWMAP_TYPE_PCF",[Gr]:"SHADOWMAP_TYPE_VSM"};function pT(t){return hT[t.shadowMapType]||"SHADOWMAP_TYPE_BASIC"}const mT={[Ls]:"ENVMAP_TYPE_CUBE",[xr]:"ENVMAP_TYPE_CUBE",[qa]:"ENVMAP_TYPE_CUBE_UV"};function gT(t){return t.envMap===!1?"ENVMAP_TYPE_CUBE":mT[t.envMapMode]||"ENVMAP_TYPE_CUBE"}const _T={[xr]:"ENVMAP_MODE_REFRACTION"};function vT(t){return t.envMap===!1?"ENVMAP_MODE_REFLECTION":_T[t.envMapMode]||"ENVMAP_MODE_REFLECTION"}const xT={[Nu]:"ENVMAP_BLENDING_MULTIPLY",[HS]:"ENVMAP_BLENDING_MIX",[WS]:"ENVMAP_BLENDING_ADD"};function ST(t){return t.envMap===!1?"ENVMAP_BLENDING_NONE":xT[t.combine]||"ENVMAP_BLENDING_NONE"}function MT(t){const e=t.envMapCubeUVHeight;if(e===null)return null;const n=Math.log2(e)-2,i=1/e;return{texelWidth:1/(3*Math.max(Math.pow(2,n),7*16)),texelHeight:i,maxMip:n}}function yT(t,e,n,i){const s=t.getContext(),r=n.defines;let o=n.vertexShader,a=n.fragmentShader;const l=pT(n),c=gT(n),u=vT(n),f=ST(n),d=MT(n),p=rT(n),g=oT(r),M=s.createProgram();let _,m,v=n.glslVersion?"#version "+n.glslVersion+`
`:"";n.isRawShaderMaterial?(_=["#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,g].filter(Wr).join(`
`),_.length>0&&(_+=`
`),m=["#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,g].filter(Wr).join(`
`),m.length>0&&(m+=`
`)):(_=[mh(n),"#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,g,n.extensionClipCullDistance?"#define USE_CLIP_DISTANCE":"",n.batching?"#define USE_BATCHING":"",n.batchingColor?"#define USE_BATCHING_COLOR":"",n.instancing?"#define USE_INSTANCING":"",n.instancingColor?"#define USE_INSTANCING_COLOR":"",n.instancingMorph?"#define USE_INSTANCING_MORPH":"",n.useFog&&n.fog?"#define USE_FOG":"",n.useFog&&n.fogExp2?"#define FOG_EXP2":"",n.map?"#define USE_MAP":"",n.envMap?"#define USE_ENVMAP":"",n.envMap?"#define "+u:"",n.lightMap?"#define USE_LIGHTMAP":"",n.aoMap?"#define USE_AOMAP":"",n.bumpMap?"#define USE_BUMPMAP":"",n.normalMap?"#define USE_NORMALMAP":"",n.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",n.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",n.displacementMap?"#define USE_DISPLACEMENTMAP":"",n.emissiveMap?"#define USE_EMISSIVEMAP":"",n.anisotropy?"#define USE_ANISOTROPY":"",n.anisotropyMap?"#define USE_ANISOTROPYMAP":"",n.clearcoatMap?"#define USE_CLEARCOATMAP":"",n.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",n.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",n.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",n.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",n.specularMap?"#define USE_SPECULARMAP":"",n.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",n.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",n.roughnessMap?"#define USE_ROUGHNESSMAP":"",n.metalnessMap?"#define USE_METALNESSMAP":"",n.alphaMap?"#define USE_ALPHAMAP":"",n.alphaHash?"#define USE_ALPHAHASH":"",n.transmission?"#define USE_TRANSMISSION":"",n.transmissionMap?"#define USE_TRANSMISSIONMAP":"",n.thicknessMap?"#define USE_THICKNESSMAP":"",n.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",n.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",n.mapUv?"#define MAP_UV "+n.mapUv:"",n.alphaMapUv?"#define ALPHAMAP_UV "+n.alphaMapUv:"",n.lightMapUv?"#define LIGHTMAP_UV "+n.lightMapUv:"",n.aoMapUv?"#define AOMAP_UV "+n.aoMapUv:"",n.emissiveMapUv?"#define EMISSIVEMAP_UV "+n.emissiveMapUv:"",n.bumpMapUv?"#define BUMPMAP_UV "+n.bumpMapUv:"",n.normalMapUv?"#define NORMALMAP_UV "+n.normalMapUv:"",n.displacementMapUv?"#define DISPLACEMENTMAP_UV "+n.displacementMapUv:"",n.metalnessMapUv?"#define METALNESSMAP_UV "+n.metalnessMapUv:"",n.roughnessMapUv?"#define ROUGHNESSMAP_UV "+n.roughnessMapUv:"",n.anisotropyMapUv?"#define ANISOTROPYMAP_UV "+n.anisotropyMapUv:"",n.clearcoatMapUv?"#define CLEARCOATMAP_UV "+n.clearcoatMapUv:"",n.clearcoatNormalMapUv?"#define CLEARCOAT_NORMALMAP_UV "+n.clearcoatNormalMapUv:"",n.clearcoatRoughnessMapUv?"#define CLEARCOAT_ROUGHNESSMAP_UV "+n.clearcoatRoughnessMapUv:"",n.iridescenceMapUv?"#define IRIDESCENCEMAP_UV "+n.iridescenceMapUv:"",n.iridescenceThicknessMapUv?"#define IRIDESCENCE_THICKNESSMAP_UV "+n.iridescenceThicknessMapUv:"",n.sheenColorMapUv?"#define SHEEN_COLORMAP_UV "+n.sheenColorMapUv:"",n.sheenRoughnessMapUv?"#define SHEEN_ROUGHNESSMAP_UV "+n.sheenRoughnessMapUv:"",n.specularMapUv?"#define SPECULARMAP_UV "+n.specularMapUv:"",n.specularColorMapUv?"#define SPECULAR_COLORMAP_UV "+n.specularColorMapUv:"",n.specularIntensityMapUv?"#define SPECULAR_INTENSITYMAP_UV "+n.specularIntensityMapUv:"",n.transmissionMapUv?"#define TRANSMISSIONMAP_UV "+n.transmissionMapUv:"",n.thicknessMapUv?"#define THICKNESSMAP_UV "+n.thicknessMapUv:"",n.vertexTangents&&n.flatShading===!1?"#define USE_TANGENT":"",n.vertexNormals?"#define HAS_NORMAL":"",n.vertexColors?"#define USE_COLOR":"",n.vertexAlphas?"#define USE_COLOR_ALPHA":"",n.vertexUv1s?"#define USE_UV1":"",n.vertexUv2s?"#define USE_UV2":"",n.vertexUv3s?"#define USE_UV3":"",n.pointsUvs?"#define USE_POINTS_UV":"",n.flatShading?"#define FLAT_SHADED":"",n.skinning?"#define USE_SKINNING":"",n.morphTargets?"#define USE_MORPHTARGETS":"",n.morphNormals&&n.flatShading===!1?"#define USE_MORPHNORMALS":"",n.morphColors?"#define USE_MORPHCOLORS":"",n.morphTargetsCount>0?"#define MORPHTARGETS_TEXTURE_STRIDE "+n.morphTextureStride:"",n.morphTargetsCount>0?"#define MORPHTARGETS_COUNT "+n.morphTargetsCount:"",n.doubleSided?"#define DOUBLE_SIDED":"",n.flipSided?"#define FLIP_SIDED":"",n.shadowMapEnabled?"#define USE_SHADOWMAP":"",n.shadowMapEnabled?"#define "+l:"",n.sizeAttenuation?"#define USE_SIZEATTENUATION":"",n.numLightProbes>0?"#define USE_LIGHT_PROBES":"",n.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",n.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 modelMatrix;","uniform mat4 modelViewMatrix;","uniform mat4 projectionMatrix;","uniform mat4 viewMatrix;","uniform mat3 normalMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;","#ifdef USE_INSTANCING","	attribute mat4 instanceMatrix;","#endif","#ifdef USE_INSTANCING_COLOR","	attribute vec3 instanceColor;","#endif","#ifdef USE_INSTANCING_MORPH","	uniform sampler2D morphTexture;","#endif","attribute vec3 position;","attribute vec3 normal;","attribute vec2 uv;","#ifdef USE_UV1","	attribute vec2 uv1;","#endif","#ifdef USE_UV2","	attribute vec2 uv2;","#endif","#ifdef USE_UV3","	attribute vec2 uv3;","#endif","#ifdef USE_TANGENT","	attribute vec4 tangent;","#endif","#if defined( USE_COLOR_ALPHA )","	attribute vec4 color;","#elif defined( USE_COLOR )","	attribute vec3 color;","#endif","#ifdef USE_SKINNING","	attribute vec4 skinIndex;","	attribute vec4 skinWeight;","#endif",`
`].filter(Wr).join(`
`),m=[mh(n),"#define SHADER_TYPE "+n.shaderType,"#define SHADER_NAME "+n.shaderName,g,n.useFog&&n.fog?"#define USE_FOG":"",n.useFog&&n.fogExp2?"#define FOG_EXP2":"",n.alphaToCoverage?"#define ALPHA_TO_COVERAGE":"",n.map?"#define USE_MAP":"",n.matcap?"#define USE_MATCAP":"",n.envMap?"#define USE_ENVMAP":"",n.envMap?"#define "+c:"",n.envMap?"#define "+u:"",n.envMap?"#define "+f:"",d?"#define CUBEUV_TEXEL_WIDTH "+d.texelWidth:"",d?"#define CUBEUV_TEXEL_HEIGHT "+d.texelHeight:"",d?"#define CUBEUV_MAX_MIP "+d.maxMip+".0":"",n.lightMap?"#define USE_LIGHTMAP":"",n.aoMap?"#define USE_AOMAP":"",n.bumpMap?"#define USE_BUMPMAP":"",n.normalMap?"#define USE_NORMALMAP":"",n.normalMapObjectSpace?"#define USE_NORMALMAP_OBJECTSPACE":"",n.normalMapTangentSpace?"#define USE_NORMALMAP_TANGENTSPACE":"",n.packedNormalMap?"#define USE_PACKED_NORMALMAP":"",n.emissiveMap?"#define USE_EMISSIVEMAP":"",n.anisotropy?"#define USE_ANISOTROPY":"",n.anisotropyMap?"#define USE_ANISOTROPYMAP":"",n.clearcoat?"#define USE_CLEARCOAT":"",n.clearcoatMap?"#define USE_CLEARCOATMAP":"",n.clearcoatRoughnessMap?"#define USE_CLEARCOAT_ROUGHNESSMAP":"",n.clearcoatNormalMap?"#define USE_CLEARCOAT_NORMALMAP":"",n.dispersion?"#define USE_DISPERSION":"",n.iridescence?"#define USE_IRIDESCENCE":"",n.iridescenceMap?"#define USE_IRIDESCENCEMAP":"",n.iridescenceThicknessMap?"#define USE_IRIDESCENCE_THICKNESSMAP":"",n.specularMap?"#define USE_SPECULARMAP":"",n.specularColorMap?"#define USE_SPECULAR_COLORMAP":"",n.specularIntensityMap?"#define USE_SPECULAR_INTENSITYMAP":"",n.roughnessMap?"#define USE_ROUGHNESSMAP":"",n.metalnessMap?"#define USE_METALNESSMAP":"",n.alphaMap?"#define USE_ALPHAMAP":"",n.alphaTest?"#define USE_ALPHATEST":"",n.alphaHash?"#define USE_ALPHAHASH":"",n.sheen?"#define USE_SHEEN":"",n.sheenColorMap?"#define USE_SHEEN_COLORMAP":"",n.sheenRoughnessMap?"#define USE_SHEEN_ROUGHNESSMAP":"",n.transmission?"#define USE_TRANSMISSION":"",n.transmissionMap?"#define USE_TRANSMISSIONMAP":"",n.thicknessMap?"#define USE_THICKNESSMAP":"",n.vertexTangents&&n.flatShading===!1?"#define USE_TANGENT":"",n.vertexColors||n.instancingColor?"#define USE_COLOR":"",n.vertexAlphas||n.batchingColor?"#define USE_COLOR_ALPHA":"",n.vertexUv1s?"#define USE_UV1":"",n.vertexUv2s?"#define USE_UV2":"",n.vertexUv3s?"#define USE_UV3":"",n.pointsUvs?"#define USE_POINTS_UV":"",n.gradientMap?"#define USE_GRADIENTMAP":"",n.flatShading?"#define FLAT_SHADED":"",n.doubleSided?"#define DOUBLE_SIDED":"",n.flipSided?"#define FLIP_SIDED":"",n.shadowMapEnabled?"#define USE_SHADOWMAP":"",n.shadowMapEnabled?"#define "+l:"",n.premultipliedAlpha?"#define PREMULTIPLIED_ALPHA":"",n.numLightProbes>0?"#define USE_LIGHT_PROBES":"",n.numLightProbeGrids>0?"#define USE_LIGHT_PROBES_GRID":"",n.decodeVideoTexture?"#define DECODE_VIDEO_TEXTURE":"",n.decodeVideoTextureEmissive?"#define DECODE_VIDEO_TEXTURE_EMISSIVE":"",n.logarithmicDepthBuffer?"#define USE_LOGARITHMIC_DEPTH_BUFFER":"",n.reversedDepthBuffer?"#define USE_REVERSED_DEPTH_BUFFER":"","uniform mat4 viewMatrix;","uniform vec3 cameraPosition;","uniform bool isOrthographic;",n.toneMapping!==li?"#define TONE_MAPPING":"",n.toneMapping!==li?ut.tonemapping_pars_fragment:"",n.toneMapping!==li?iT("toneMapping",n.toneMapping):"",n.dithering?"#define DITHERING":"",n.opaque?"#define OPAQUE":"",ut.colorspace_pars_fragment,tT("linearToOutputTexel",n.outputColorSpace),sT(),n.useDepthPacking?"#define DEPTH_PACKING "+n.depthPacking:"",`
`].filter(Wr).join(`
`)),o=cu(o),o=fh(o,n),o=hh(o,n),a=cu(a),a=fh(a,n),a=hh(a,n),o=ph(o),a=ph(a),n.isRawShaderMaterial!==!0&&(v=`#version 300 es
`,_=[p,"#define attribute in","#define varying out","#define texture2D texture"].join(`
`)+`
`+_,m=["#define varying in",n.glslVersion===Af?"":"layout(location = 0) out highp vec4 pc_fragColor;",n.glslVersion===Af?"":"#define gl_FragColor pc_fragColor","#define gl_FragDepthEXT gl_FragDepth","#define texture2D texture","#define textureCube texture","#define texture2DProj textureProj","#define texture2DLodEXT textureLod","#define texture2DProjLodEXT textureProjLod","#define textureCubeLodEXT textureLod","#define texture2DGradEXT textureGrad","#define texture2DProjGradEXT textureProjGrad","#define textureCubeGradEXT textureGrad"].join(`
`)+`
`+m);const w=v+_+o,b=v+m+a,L=ch(s,s.VERTEX_SHADER,w),C=ch(s,s.FRAGMENT_SHADER,b);s.attachShader(M,L),s.attachShader(M,C),n.index0AttributeName!==void 0?s.bindAttribLocation(M,0,n.index0AttributeName):n.morphTargets===!0&&s.bindAttribLocation(M,0,"position"),s.linkProgram(M);function T(D){if(t.debug.checkShaderErrors){const F=s.getProgramInfoLog(M)||"",Z=s.getShaderInfoLog(L)||"",ee=s.getShaderInfoLog(C)||"",G=F.trim(),q=Z.trim(),k=ee.trim();let I=!0,R=!0;if(s.getProgramParameter(M,s.LINK_STATUS)===!1)if(I=!1,typeof t.debug.onShaderError=="function")t.debug.onShaderError(s,M,L,C);else{const re=dh(s,L,"vertex"),Me=dh(s,C,"fragment");gt("THREE.WebGLProgram: Shader Error "+s.getError()+" - VALIDATE_STATUS "+s.getProgramParameter(M,s.VALIDATE_STATUS)+`

Material Name: `+D.name+`
Material Type: `+D.type+`

Program Info Log: `+G+`
`+re+`
`+Me)}else G!==""?tt("WebGLProgram: Program Info Log:",G):(q===""||k==="")&&(R=!1);R&&(D.diagnostics={runnable:I,programLog:G,vertexShader:{log:q,prefix:_},fragmentShader:{log:k,prefix:m}})}s.deleteShader(L),s.deleteShader(C),x=new ca(s,M),E=aT(s,M)}let x;this.getUniforms=function(){return x===void 0&&T(this),x};let E;this.getAttributes=function(){return E===void 0&&T(this),E};let V=n.rendererExtensionParallelShaderCompile===!1;return this.isReady=function(){return V===!1&&(V=s.getProgramParameter(M,ZE)),V},this.destroy=function(){i.releaseStatesOfProgram(this),s.deleteProgram(M),this.program=void 0},this.type=n.shaderType,this.name=n.shaderName,this.id=JE++,this.cacheKey=e,this.usedTimes=1,this.program=M,this.vertexShader=L,this.fragmentShader=C,this}let bT=0;class ET{constructor(){this.shaderCache=new Map,this.materialCache=new Map}update(e){const n=e.vertexShader,i=e.fragmentShader,s=this._getShaderStage(n),r=this._getShaderStage(i),o=this._getShaderCacheForMaterial(e);return o.has(s)===!1&&(o.add(s),s.usedTimes++),o.has(r)===!1&&(o.add(r),r.usedTimes++),this}remove(e){const n=this.materialCache.get(e);for(const i of n)i.usedTimes--,i.usedTimes===0&&this.shaderCache.delete(i.code);return this.materialCache.delete(e),this}getVertexShaderID(e){return this._getShaderStage(e.vertexShader).id}getFragmentShaderID(e){return this._getShaderStage(e.fragmentShader).id}dispose(){this.shaderCache.clear(),this.materialCache.clear()}_getShaderCacheForMaterial(e){const n=this.materialCache;let i=n.get(e);return i===void 0&&(i=new Set,n.set(e,i)),i}_getShaderStage(e){const n=this.shaderCache;let i=n.get(e);return i===void 0&&(i=new TT(e),n.set(e,i)),i}}class TT{constructor(e){this.id=bT++,this.code=e,this.usedTimes=0}}function AT(t){return t===Ds||t===Sa||t===Ma}function wT(t,e,n,i,s,r){const o=new Lm,a=new ET,l=new Set,c=[],u=new Map,f=i.logarithmicDepthBuffer;let d=i.precision;const p={MeshDepthMaterial:"depth",MeshDistanceMaterial:"distance",MeshNormalMaterial:"normal",MeshBasicMaterial:"basic",MeshLambertMaterial:"lambert",MeshPhongMaterial:"phong",MeshToonMaterial:"toon",MeshStandardMaterial:"physical",MeshPhysicalMaterial:"physical",MeshMatcapMaterial:"matcap",LineBasicMaterial:"basic",LineDashedMaterial:"dashed",PointsMaterial:"points",ShadowMaterial:"shadow",SpriteMaterial:"sprite"};function g(x){return l.add(x),x===0?"uv":`uv${x}`}function M(x,E,V,D,F,Z){const ee=D.fog,G=F.geometry,q=x.isMeshStandardMaterial||x.isMeshLambertMaterial||x.isMeshPhongMaterial?D.environment:null,k=x.isMeshStandardMaterial||x.isMeshLambertMaterial&&!x.envMap||x.isMeshPhongMaterial&&!x.envMap,I=e.get(x.envMap||q,k),R=I&&I.mapping===qa?I.image.height:null,re=p[x.type];x.precision!==null&&(d=i.getMaxPrecision(x.precision),d!==x.precision&&tt("WebGLProgram.getParameters:",x.precision,"not supported, using",d,"instead."));const Me=G.morphAttributes.position||G.morphAttributes.normal||G.morphAttributes.color,he=Me!==void 0?Me.length:0;let He=0;G.morphAttributes.position!==void 0&&(He=1),G.morphAttributes.normal!==void 0&&(He=2),G.morphAttributes.color!==void 0&&(He=3);let rt,Ke,H,N;if(re){const at=ii[re];rt=at.vertexShader,Ke=at.fragmentShader}else rt=x.vertexShader,Ke=x.fragmentShader,a.update(x),H=a.getVertexShaderID(x),N=a.getFragmentShaderID(x);const z=t.getRenderTarget(),Q=t.state.buffers.depth.getReversed(),xe=F.isInstancedMesh===!0,be=F.isBatchedMesh===!0,Je=!!x.map,P=!!x.matcap,O=!!I,J=!!x.aoMap,ue=!!x.lightMap,fe=!!x.bumpMap,me=!!x.normalMap,Ae=!!x.displacementMap,U=!!x.emissiveMap,j=!!x.metalnessMap,ie=!!x.roughnessMap,Ce=x.anisotropy>0,oe=x.clearcoat>0,De=x.dispersion>0,A=x.iridescence>0,S=x.sheen>0,$=x.transmission>0,ce=Ce&&!!x.anisotropyMap,ge=oe&&!!x.clearcoatMap,Se=oe&&!!x.clearcoatNormalMap,Ee=oe&&!!x.clearcoatRoughnessMap,de=A&&!!x.iridescenceMap,_e=A&&!!x.iridescenceThicknessMap,Ne=S&&!!x.sheenColorMap,Le=S&&!!x.sheenRoughnessMap,Te=!!x.specularMap,we=!!x.specularColorMap,nt=!!x.specularIntensityMap,ct=$&&!!x.transmissionMap,vt=$&&!!x.thicknessMap,W=!!x.gradientMap,Re=!!x.alphaMap,ve=x.alphaTest>0,Be=!!x.alphaHash,Pe=!!x.extensions;let ye=li;x.toneMapped&&(z===null||z.isXRRenderTarget===!0)&&(ye=t.toneMapping);const qe={shaderID:re,shaderType:x.type,shaderName:x.name,vertexShader:rt,fragmentShader:Ke,defines:x.defines,customVertexShaderID:H,customFragmentShaderID:N,isRawShaderMaterial:x.isRawShaderMaterial===!0,glslVersion:x.glslVersion,precision:d,batching:be,batchingColor:be&&F._colorsTexture!==null,instancing:xe,instancingColor:xe&&F.instanceColor!==null,instancingMorph:xe&&F.morphTexture!==null,outputColorSpace:z===null?t.outputColorSpace:z.isXRRenderTarget===!0?z.texture.colorSpace:ht.workingColorSpace,alphaToCoverage:!!x.alphaToCoverage,map:Je,matcap:P,envMap:O,envMapMode:O&&I.mapping,envMapCubeUVHeight:R,aoMap:J,lightMap:ue,bumpMap:fe,normalMap:me,displacementMap:Ae,emissiveMap:U,normalMapObjectSpace:me&&x.normalMapType===qS,normalMapTangentSpace:me&&x.normalMapType===ou,packedNormalMap:me&&x.normalMapType===ou&&AT(x.normalMap.format),metalnessMap:j,roughnessMap:ie,anisotropy:Ce,anisotropyMap:ce,clearcoat:oe,clearcoatMap:ge,clearcoatNormalMap:Se,clearcoatRoughnessMap:Ee,dispersion:De,iridescence:A,iridescenceMap:de,iridescenceThicknessMap:_e,sheen:S,sheenColorMap:Ne,sheenRoughnessMap:Le,specularMap:Te,specularColorMap:we,specularIntensityMap:nt,transmission:$,transmissionMap:ct,thicknessMap:vt,gradientMap:W,opaque:x.transparent===!1&&x.blending===ur&&x.alphaToCoverage===!1,alphaMap:Re,alphaTest:ve,alphaHash:Be,combine:x.combine,mapUv:Je&&g(x.map.channel),aoMapUv:J&&g(x.aoMap.channel),lightMapUv:ue&&g(x.lightMap.channel),bumpMapUv:fe&&g(x.bumpMap.channel),normalMapUv:me&&g(x.normalMap.channel),displacementMapUv:Ae&&g(x.displacementMap.channel),emissiveMapUv:U&&g(x.emissiveMap.channel),metalnessMapUv:j&&g(x.metalnessMap.channel),roughnessMapUv:ie&&g(x.roughnessMap.channel),anisotropyMapUv:ce&&g(x.anisotropyMap.channel),clearcoatMapUv:ge&&g(x.clearcoatMap.channel),clearcoatNormalMapUv:Se&&g(x.clearcoatNormalMap.channel),clearcoatRoughnessMapUv:Ee&&g(x.clearcoatRoughnessMap.channel),iridescenceMapUv:de&&g(x.iridescenceMap.channel),iridescenceThicknessMapUv:_e&&g(x.iridescenceThicknessMap.channel),sheenColorMapUv:Ne&&g(x.sheenColorMap.channel),sheenRoughnessMapUv:Le&&g(x.sheenRoughnessMap.channel),specularMapUv:Te&&g(x.specularMap.channel),specularColorMapUv:we&&g(x.specularColorMap.channel),specularIntensityMapUv:nt&&g(x.specularIntensityMap.channel),transmissionMapUv:ct&&g(x.transmissionMap.channel),thicknessMapUv:vt&&g(x.thicknessMap.channel),alphaMapUv:Re&&g(x.alphaMap.channel),vertexTangents:!!G.attributes.tangent&&(me||Ce),vertexNormals:!!G.attributes.normal,vertexColors:x.vertexColors,vertexAlphas:x.vertexColors===!0&&!!G.attributes.color&&G.attributes.color.itemSize===4,pointsUvs:F.isPoints===!0&&!!G.attributes.uv&&(Je||Re),fog:!!ee,useFog:x.fog===!0,fogExp2:!!ee&&ee.isFogExp2,flatShading:x.wireframe===!1&&(x.flatShading===!0||G.attributes.normal===void 0&&me===!1&&(x.isMeshLambertMaterial||x.isMeshPhongMaterial||x.isMeshStandardMaterial||x.isMeshPhysicalMaterial)),sizeAttenuation:x.sizeAttenuation===!0,logarithmicDepthBuffer:f,reversedDepthBuffer:Q,skinning:F.isSkinnedMesh===!0,morphTargets:G.morphAttributes.position!==void 0,morphNormals:G.morphAttributes.normal!==void 0,morphColors:G.morphAttributes.color!==void 0,morphTargetsCount:he,morphTextureStride:He,numDirLights:E.directional.length,numPointLights:E.point.length,numSpotLights:E.spot.length,numSpotLightMaps:E.spotLightMap.length,numRectAreaLights:E.rectArea.length,numHemiLights:E.hemi.length,numDirLightShadows:E.directionalShadowMap.length,numPointLightShadows:E.pointShadowMap.length,numSpotLightShadows:E.spotShadowMap.length,numSpotLightShadowsWithMaps:E.numSpotLightShadowsWithMaps,numLightProbes:E.numLightProbes,numLightProbeGrids:Z.length,numClippingPlanes:r.numPlanes,numClipIntersection:r.numIntersection,dithering:x.dithering,shadowMapEnabled:t.shadowMap.enabled&&V.length>0,shadowMapType:t.shadowMap.type,toneMapping:ye,decodeVideoTexture:Je&&x.map.isVideoTexture===!0&&ht.getTransfer(x.map.colorSpace)===Tt,decodeVideoTextureEmissive:U&&x.emissiveMap.isVideoTexture===!0&&ht.getTransfer(x.emissiveMap.colorSpace)===Tt,premultipliedAlpha:x.premultipliedAlpha,doubleSided:x.side===Ti,flipSided:x.side===xn,useDepthPacking:x.depthPacking>=0,depthPacking:x.depthPacking||0,index0AttributeName:x.index0AttributeName,extensionClipCullDistance:Pe&&x.extensions.clipCullDistance===!0&&n.has("WEBGL_clip_cull_distance"),extensionMultiDraw:(Pe&&x.extensions.multiDraw===!0||be)&&n.has("WEBGL_multi_draw"),rendererExtensionParallelShaderCompile:n.has("KHR_parallel_shader_compile"),customProgramCacheKey:x.customProgramCacheKey()};return qe.vertexUv1s=l.has(1),qe.vertexUv2s=l.has(2),qe.vertexUv3s=l.has(3),l.clear(),qe}function _(x){const E=[];if(x.shaderID?E.push(x.shaderID):(E.push(x.customVertexShaderID),E.push(x.customFragmentShaderID)),x.defines!==void 0)for(const V in x.defines)E.push(V),E.push(x.defines[V]);return x.isRawShaderMaterial===!1&&(m(E,x),v(E,x),E.push(t.outputColorSpace)),E.push(x.customProgramCacheKey),E.join()}function m(x,E){x.push(E.precision),x.push(E.outputColorSpace),x.push(E.envMapMode),x.push(E.envMapCubeUVHeight),x.push(E.mapUv),x.push(E.alphaMapUv),x.push(E.lightMapUv),x.push(E.aoMapUv),x.push(E.bumpMapUv),x.push(E.normalMapUv),x.push(E.displacementMapUv),x.push(E.emissiveMapUv),x.push(E.metalnessMapUv),x.push(E.roughnessMapUv),x.push(E.anisotropyMapUv),x.push(E.clearcoatMapUv),x.push(E.clearcoatNormalMapUv),x.push(E.clearcoatRoughnessMapUv),x.push(E.iridescenceMapUv),x.push(E.iridescenceThicknessMapUv),x.push(E.sheenColorMapUv),x.push(E.sheenRoughnessMapUv),x.push(E.specularMapUv),x.push(E.specularColorMapUv),x.push(E.specularIntensityMapUv),x.push(E.transmissionMapUv),x.push(E.thicknessMapUv),x.push(E.combine),x.push(E.fogExp2),x.push(E.sizeAttenuation),x.push(E.morphTargetsCount),x.push(E.morphAttributeCount),x.push(E.numDirLights),x.push(E.numPointLights),x.push(E.numSpotLights),x.push(E.numSpotLightMaps),x.push(E.numHemiLights),x.push(E.numRectAreaLights),x.push(E.numDirLightShadows),x.push(E.numPointLightShadows),x.push(E.numSpotLightShadows),x.push(E.numSpotLightShadowsWithMaps),x.push(E.numLightProbes),x.push(E.shadowMapType),x.push(E.toneMapping),x.push(E.numClippingPlanes),x.push(E.numClipIntersection),x.push(E.depthPacking)}function v(x,E){o.disableAll(),E.instancing&&o.enable(0),E.instancingColor&&o.enable(1),E.instancingMorph&&o.enable(2),E.matcap&&o.enable(3),E.envMap&&o.enable(4),E.normalMapObjectSpace&&o.enable(5),E.normalMapTangentSpace&&o.enable(6),E.clearcoat&&o.enable(7),E.iridescence&&o.enable(8),E.alphaTest&&o.enable(9),E.vertexColors&&o.enable(10),E.vertexAlphas&&o.enable(11),E.vertexUv1s&&o.enable(12),E.vertexUv2s&&o.enable(13),E.vertexUv3s&&o.enable(14),E.vertexTangents&&o.enable(15),E.anisotropy&&o.enable(16),E.alphaHash&&o.enable(17),E.batching&&o.enable(18),E.dispersion&&o.enable(19),E.batchingColor&&o.enable(20),E.gradientMap&&o.enable(21),E.packedNormalMap&&o.enable(22),E.vertexNormals&&o.enable(23),x.push(o.mask),o.disableAll(),E.fog&&o.enable(0),E.useFog&&o.enable(1),E.flatShading&&o.enable(2),E.logarithmicDepthBuffer&&o.enable(3),E.reversedDepthBuffer&&o.enable(4),E.skinning&&o.enable(5),E.morphTargets&&o.enable(6),E.morphNormals&&o.enable(7),E.morphColors&&o.enable(8),E.premultipliedAlpha&&o.enable(9),E.shadowMapEnabled&&o.enable(10),E.doubleSided&&o.enable(11),E.flipSided&&o.enable(12),E.useDepthPacking&&o.enable(13),E.dithering&&o.enable(14),E.transmission&&o.enable(15),E.sheen&&o.enable(16),E.opaque&&o.enable(17),E.pointsUvs&&o.enable(18),E.decodeVideoTexture&&o.enable(19),E.decodeVideoTextureEmissive&&o.enable(20),E.alphaToCoverage&&o.enable(21),E.numLightProbeGrids>0&&o.enable(22),x.push(o.mask)}function w(x){const E=p[x.type];let V;if(E){const D=ii[E];V=XM.clone(D.uniforms)}else V=x.uniforms;return V}function b(x,E){let V=u.get(E);return V!==void 0?++V.usedTimes:(V=new yT(t,E,x,s),c.push(V),u.set(E,V)),V}function L(x){if(--x.usedTimes===0){const E=c.indexOf(x);c[E]=c[c.length-1],c.pop(),u.delete(x.cacheKey),x.destroy()}}function C(x){a.remove(x)}function T(){a.dispose()}return{getParameters:M,getProgramCacheKey:_,getUniforms:w,acquireProgram:b,releaseProgram:L,releaseShaderCache:C,programs:c,dispose:T}}function CT(){let t=new WeakMap;function e(o){return t.has(o)}function n(o){let a=t.get(o);return a===void 0&&(a={},t.set(o,a)),a}function i(o){t.delete(o)}function s(o,a,l){t.get(o)[a]=l}function r(){t=new WeakMap}return{has:e,get:n,remove:i,update:s,dispose:r}}function RT(t,e){return t.groupOrder!==e.groupOrder?t.groupOrder-e.groupOrder:t.renderOrder!==e.renderOrder?t.renderOrder-e.renderOrder:t.material.id!==e.material.id?t.material.id-e.material.id:t.materialVariant!==e.materialVariant?t.materialVariant-e.materialVariant:t.z!==e.z?t.z-e.z:t.id-e.id}function gh(t,e){return t.groupOrder!==e.groupOrder?t.groupOrder-e.groupOrder:t.renderOrder!==e.renderOrder?t.renderOrder-e.renderOrder:t.z!==e.z?e.z-t.z:t.id-e.id}function _h(){const t=[];let e=0;const n=[],i=[],s=[];function r(){e=0,n.length=0,i.length=0,s.length=0}function o(d){let p=0;return d.isInstancedMesh&&(p+=2),d.isSkinnedMesh&&(p+=1),p}function a(d,p,g,M,_,m){let v=t[e];return v===void 0?(v={id:d.id,object:d,geometry:p,material:g,materialVariant:o(d),groupOrder:M,renderOrder:d.renderOrder,z:_,group:m},t[e]=v):(v.id=d.id,v.object=d,v.geometry=p,v.material=g,v.materialVariant=o(d),v.groupOrder=M,v.renderOrder=d.renderOrder,v.z=_,v.group=m),e++,v}function l(d,p,g,M,_,m){const v=a(d,p,g,M,_,m);g.transmission>0?i.push(v):g.transparent===!0?s.push(v):n.push(v)}function c(d,p,g,M,_,m){const v=a(d,p,g,M,_,m);g.transmission>0?i.unshift(v):g.transparent===!0?s.unshift(v):n.unshift(v)}function u(d,p){n.length>1&&n.sort(d||RT),i.length>1&&i.sort(p||gh),s.length>1&&s.sort(p||gh)}function f(){for(let d=e,p=t.length;d<p;d++){const g=t[d];if(g.id===null)break;g.id=null,g.object=null,g.geometry=null,g.material=null,g.group=null}}return{opaque:n,transmissive:i,transparent:s,init:r,push:l,unshift:c,finish:f,sort:u}}function PT(){let t=new WeakMap;function e(i,s){const r=t.get(i);let o;return r===void 0?(o=new _h,t.set(i,[o])):s>=r.length?(o=new _h,r.push(o)):o=r[s],o}function n(){t=new WeakMap}return{get:e,dispose:n}}function IT(){const t={};return{get:function(e){if(t[e.id]!==void 0)return t[e.id];let n;switch(e.type){case"DirectionalLight":n={direction:new te,color:new _t};break;case"SpotLight":n={position:new te,direction:new te,color:new _t,distance:0,coneCos:0,penumbraCos:0,decay:0};break;case"PointLight":n={position:new te,color:new _t,distance:0,decay:0};break;case"HemisphereLight":n={direction:new te,skyColor:new _t,groundColor:new _t};break;case"RectAreaLight":n={color:new _t,position:new te,halfWidth:new te,halfHeight:new te};break}return t[e.id]=n,n}}}function LT(){const t={};return{get:function(e){if(t[e.id]!==void 0)return t[e.id];let n;switch(e.type){case"DirectionalLight":n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new xt};break;case"SpotLight":n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new xt};break;case"PointLight":n={shadowIntensity:1,shadowBias:0,shadowNormalBias:0,shadowRadius:1,shadowMapSize:new xt,shadowCameraNear:1,shadowCameraFar:1e3};break}return t[e.id]=n,n}}}let DT=0;function NT(t,e){return(e.castShadow?2:0)-(t.castShadow?2:0)+(e.map?1:0)-(t.map?1:0)}function UT(t){const e=new IT,n=LT(),i={version:0,hash:{directionalLength:-1,pointLength:-1,spotLength:-1,rectAreaLength:-1,hemiLength:-1,numDirectionalShadows:-1,numPointShadows:-1,numSpotShadows:-1,numSpotMaps:-1,numLightProbes:-1},ambient:[0,0,0],probe:[],directional:[],directionalShadow:[],directionalShadowMap:[],directionalShadowMatrix:[],spot:[],spotLightMap:[],spotShadow:[],spotShadowMap:[],spotLightMatrix:[],rectArea:[],rectAreaLTC1:null,rectAreaLTC2:null,point:[],pointShadow:[],pointShadowMap:[],pointShadowMatrix:[],hemi:[],numSpotLightShadowsWithMaps:0,numLightProbes:0};for(let c=0;c<9;c++)i.probe.push(new te);const s=new te,r=new $t,o=new $t;function a(c){let u=0,f=0,d=0;for(let E=0;E<9;E++)i.probe[E].set(0,0,0);let p=0,g=0,M=0,_=0,m=0,v=0,w=0,b=0,L=0,C=0,T=0;c.sort(NT);for(let E=0,V=c.length;E<V;E++){const D=c[E],F=D.color,Z=D.intensity,ee=D.distance;let G=null;if(D.shadow&&D.shadow.map&&(D.shadow.map.texture.format===Ds?G=D.shadow.map.texture:G=D.shadow.map.depthTexture||D.shadow.map.texture),D.isAmbientLight)u+=F.r*Z,f+=F.g*Z,d+=F.b*Z;else if(D.isLightProbe){for(let q=0;q<9;q++)i.probe[q].addScaledVector(D.sh.coefficients[q],Z);T++}else if(D.isDirectionalLight){const q=e.get(D);if(q.color.copy(D.color).multiplyScalar(D.intensity),D.castShadow){const k=D.shadow,I=n.get(D);I.shadowIntensity=k.intensity,I.shadowBias=k.bias,I.shadowNormalBias=k.normalBias,I.shadowRadius=k.radius,I.shadowMapSize=k.mapSize,i.directionalShadow[p]=I,i.directionalShadowMap[p]=G,i.directionalShadowMatrix[p]=D.shadow.matrix,v++}i.directional[p]=q,p++}else if(D.isSpotLight){const q=e.get(D);q.position.setFromMatrixPosition(D.matrixWorld),q.color.copy(F).multiplyScalar(Z),q.distance=ee,q.coneCos=Math.cos(D.angle),q.penumbraCos=Math.cos(D.angle*(1-D.penumbra)),q.decay=D.decay,i.spot[M]=q;const k=D.shadow;if(D.map&&(i.spotLightMap[L]=D.map,L++,k.updateMatrices(D),D.castShadow&&C++),i.spotLightMatrix[M]=k.matrix,D.castShadow){const I=n.get(D);I.shadowIntensity=k.intensity,I.shadowBias=k.bias,I.shadowNormalBias=k.normalBias,I.shadowRadius=k.radius,I.shadowMapSize=k.mapSize,i.spotShadow[M]=I,i.spotShadowMap[M]=G,b++}M++}else if(D.isRectAreaLight){const q=e.get(D);q.color.copy(F).multiplyScalar(Z),q.halfWidth.set(D.width*.5,0,0),q.halfHeight.set(0,D.height*.5,0),i.rectArea[_]=q,_++}else if(D.isPointLight){const q=e.get(D);if(q.color.copy(D.color).multiplyScalar(D.intensity),q.distance=D.distance,q.decay=D.decay,D.castShadow){const k=D.shadow,I=n.get(D);I.shadowIntensity=k.intensity,I.shadowBias=k.bias,I.shadowNormalBias=k.normalBias,I.shadowRadius=k.radius,I.shadowMapSize=k.mapSize,I.shadowCameraNear=k.camera.near,I.shadowCameraFar=k.camera.far,i.pointShadow[g]=I,i.pointShadowMap[g]=G,i.pointShadowMatrix[g]=D.shadow.matrix,w++}i.point[g]=q,g++}else if(D.isHemisphereLight){const q=e.get(D);q.skyColor.copy(D.color).multiplyScalar(Z),q.groundColor.copy(D.groundColor).multiplyScalar(Z),i.hemi[m]=q,m++}}_>0&&(t.has("OES_texture_float_linear")===!0?(i.rectAreaLTC1=Ue.LTC_FLOAT_1,i.rectAreaLTC2=Ue.LTC_FLOAT_2):(i.rectAreaLTC1=Ue.LTC_HALF_1,i.rectAreaLTC2=Ue.LTC_HALF_2)),i.ambient[0]=u,i.ambient[1]=f,i.ambient[2]=d;const x=i.hash;(x.directionalLength!==p||x.pointLength!==g||x.spotLength!==M||x.rectAreaLength!==_||x.hemiLength!==m||x.numDirectionalShadows!==v||x.numPointShadows!==w||x.numSpotShadows!==b||x.numSpotMaps!==L||x.numLightProbes!==T)&&(i.directional.length=p,i.spot.length=M,i.rectArea.length=_,i.point.length=g,i.hemi.length=m,i.directionalShadow.length=v,i.directionalShadowMap.length=v,i.pointShadow.length=w,i.pointShadowMap.length=w,i.spotShadow.length=b,i.spotShadowMap.length=b,i.directionalShadowMatrix.length=v,i.pointShadowMatrix.length=w,i.spotLightMatrix.length=b+L-C,i.spotLightMap.length=L,i.numSpotLightShadowsWithMaps=C,i.numLightProbes=T,x.directionalLength=p,x.pointLength=g,x.spotLength=M,x.rectAreaLength=_,x.hemiLength=m,x.numDirectionalShadows=v,x.numPointShadows=w,x.numSpotShadows=b,x.numSpotMaps=L,x.numLightProbes=T,i.version=DT++)}function l(c,u){let f=0,d=0,p=0,g=0,M=0;const _=u.matrixWorldInverse;for(let m=0,v=c.length;m<v;m++){const w=c[m];if(w.isDirectionalLight){const b=i.directional[f];b.direction.setFromMatrixPosition(w.matrixWorld),s.setFromMatrixPosition(w.target.matrixWorld),b.direction.sub(s),b.direction.transformDirection(_),f++}else if(w.isSpotLight){const b=i.spot[p];b.position.setFromMatrixPosition(w.matrixWorld),b.position.applyMatrix4(_),b.direction.setFromMatrixPosition(w.matrixWorld),s.setFromMatrixPosition(w.target.matrixWorld),b.direction.sub(s),b.direction.transformDirection(_),p++}else if(w.isRectAreaLight){const b=i.rectArea[g];b.position.setFromMatrixPosition(w.matrixWorld),b.position.applyMatrix4(_),o.identity(),r.copy(w.matrixWorld),r.premultiply(_),o.extractRotation(r),b.halfWidth.set(w.width*.5,0,0),b.halfHeight.set(0,w.height*.5,0),b.halfWidth.applyMatrix4(o),b.halfHeight.applyMatrix4(o),g++}else if(w.isPointLight){const b=i.point[d];b.position.setFromMatrixPosition(w.matrixWorld),b.position.applyMatrix4(_),d++}else if(w.isHemisphereLight){const b=i.hemi[M];b.direction.setFromMatrixPosition(w.matrixWorld),b.direction.transformDirection(_),M++}}}return{setup:a,setupView:l,state:i}}function vh(t){const e=new UT(t),n=[],i=[],s=[];function r(d){f.camera=d,n.length=0,i.length=0,s.length=0}function o(d){n.push(d)}function a(d){i.push(d)}function l(d){s.push(d)}function c(){e.setup(n)}function u(d){e.setupView(n,d)}const f={lightsArray:n,shadowsArray:i,lightProbeGridArray:s,camera:null,lights:e,transmissionRenderTarget:{},textureUnits:0};return{init:r,state:f,setupLights:c,setupLightsView:u,pushLight:o,pushShadow:a,pushLightProbeGrid:l}}function FT(t){let e=new WeakMap;function n(s,r=0){const o=e.get(s);let a;return o===void 0?(a=new vh(t),e.set(s,[a])):r>=o.length?(a=new vh(t),o.push(a)):a=o[r],a}function i(){e=new WeakMap}return{get:n,dispose:i}}const OT=`void main() {
	gl_Position = vec4( position, 1.0 );
}`,BT=`uniform sampler2D shadow_pass;
uniform vec2 resolution;
uniform float radius;
void main() {
	const float samples = float( VSM_SAMPLES );
	float mean = 0.0;
	float squared_mean = 0.0;
	float uvStride = samples <= 1.0 ? 0.0 : 2.0 / ( samples - 1.0 );
	float uvStart = samples <= 1.0 ? 0.0 : - 1.0;
	for ( float i = 0.0; i < samples; i ++ ) {
		float uvOffset = uvStart + i * uvStride;
		#ifdef HORIZONTAL_PASS
			vec2 distribution = texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( uvOffset, 0.0 ) * radius ) / resolution ).rg;
			mean += distribution.x;
			squared_mean += distribution.y * distribution.y + distribution.x * distribution.x;
		#else
			float depth = texture2D( shadow_pass, ( gl_FragCoord.xy + vec2( 0.0, uvOffset ) * radius ) / resolution ).r;
			mean += depth;
			squared_mean += depth * depth;
		#endif
	}
	mean = mean / samples;
	squared_mean = squared_mean / samples;
	float std_dev = sqrt( max( 0.0, squared_mean - mean * mean ) );
	gl_FragColor = vec4( mean, std_dev, 0.0, 1.0 );
}`,kT=[new te(1,0,0),new te(-1,0,0),new te(0,1,0),new te(0,-1,0),new te(0,0,1),new te(0,0,-1)],VT=[new te(0,-1,0),new te(0,-1,0),new te(0,0,1),new te(0,0,-1),new te(0,-1,0),new te(0,-1,0)],xh=new $t,Br=new te,Kl=new te;function zT(t,e,n){let i=new Xu;const s=new xt,r=new xt,o=new Bt,a=new ZM,l=new JM,c={},u=n.maxTextureSize,f={[as]:xn,[xn]:as,[Ti]:Ti},d=new fi({defines:{VSM_SAMPLES:8},uniforms:{shadow_pass:{value:null},resolution:{value:new xt},radius:{value:4}},vertexShader:OT,fragmentShader:BT}),p=d.clone();p.defines.HORIZONTAL_PASS=1;const g=new $n;g.setAttribute("position",new ui(new Float32Array([-1,-1,.5,3,-1,.5,-1,3,.5]),3));const M=new Jt(g,d),_=this;this.enabled=!1,this.autoUpdate=!0,this.needsUpdate=!1,this.type=sa;let m=this.type;this.render=function(C,T,x){if(_.enabled===!1||_.autoUpdate===!1&&_.needsUpdate===!1||C.length===0)return;this.type===ES&&(tt("WebGLShadowMap: PCFSoftShadowMap has been deprecated. Using PCFShadowMap instead."),this.type=sa);const E=t.getRenderTarget(),V=t.getActiveCubeFace(),D=t.getActiveMipmapLevel(),F=t.state;F.setBlending(Ii),F.buffers.depth.getReversed()===!0?F.buffers.color.setClear(0,0,0,0):F.buffers.color.setClear(1,1,1,1),F.buffers.depth.setTest(!0),F.setScissorTest(!1);const Z=m!==this.type;Z&&T.traverse(function(ee){ee.material&&(Array.isArray(ee.material)?ee.material.forEach(G=>G.needsUpdate=!0):ee.material.needsUpdate=!0)});for(let ee=0,G=C.length;ee<G;ee++){const q=C[ee],k=q.shadow;if(k===void 0){tt("WebGLShadowMap:",q,"has no shadow.");continue}if(k.autoUpdate===!1&&k.needsUpdate===!1)continue;s.copy(k.mapSize);const I=k.getFrameExtents();s.multiply(I),r.copy(k.mapSize),(s.x>u||s.y>u)&&(s.x>u&&(r.x=Math.floor(u/I.x),s.x=r.x*I.x,k.mapSize.x=r.x),s.y>u&&(r.y=Math.floor(u/I.y),s.y=r.y*I.y,k.mapSize.y=r.y));const R=t.state.buffers.depth.getReversed();if(k.camera._reversedDepth=R,k.map===null||Z===!0){if(k.map!==null&&(k.map.depthTexture!==null&&(k.map.depthTexture.dispose(),k.map.depthTexture=null),k.map.dispose()),this.type===Gr){if(q.isPointLight){tt("WebGLShadowMap: VSM shadow maps are not supported for PointLights. Use PCF or BasicShadowMap instead.");continue}k.map=new ci(s.x,s.y,{format:Ds,type:Fi,minFilter:ln,magFilter:ln,generateMipmaps:!1}),k.map.texture.name=q.name+".shadowMap",k.map.depthTexture=new Sr(s.x,s.y,ri),k.map.depthTexture.name=q.name+".shadowMapDepth",k.map.depthTexture.format=Oi,k.map.depthTexture.compareFunction=null,k.map.depthTexture.minFilter=en,k.map.depthTexture.magFilter=en}else q.isPointLight?(k.map=new Hm(s.x),k.map.depthTexture=new WM(s.x,di)):(k.map=new ci(s.x,s.y),k.map.depthTexture=new Sr(s.x,s.y,di)),k.map.depthTexture.name=q.name+".shadowMap",k.map.depthTexture.format=Oi,this.type===sa?(k.map.depthTexture.compareFunction=R?Gu:zu,k.map.depthTexture.minFilter=ln,k.map.depthTexture.magFilter=ln):(k.map.depthTexture.compareFunction=null,k.map.depthTexture.minFilter=en,k.map.depthTexture.magFilter=en);k.camera.updateProjectionMatrix()}const re=k.map.isWebGLCubeRenderTarget?6:1;for(let Me=0;Me<re;Me++){if(k.map.isWebGLCubeRenderTarget)t.setRenderTarget(k.map,Me),t.clear();else{Me===0&&(t.setRenderTarget(k.map),t.clear());const he=k.getViewport(Me);o.set(r.x*he.x,r.y*he.y,r.x*he.z,r.y*he.w),F.viewport(o)}if(q.isPointLight){const he=k.camera,He=k.matrix,rt=q.distance||he.far;rt!==he.far&&(he.far=rt,he.updateProjectionMatrix()),Br.setFromMatrixPosition(q.matrixWorld),he.position.copy(Br),Kl.copy(he.position),Kl.add(kT[Me]),he.up.copy(VT[Me]),he.lookAt(Kl),he.updateMatrixWorld(),He.makeTranslation(-Br.x,-Br.y,-Br.z),xh.multiplyMatrices(he.projectionMatrix,he.matrixWorldInverse),k._frustum.setFromProjectionMatrix(xh,he.coordinateSystem,he.reversedDepth)}else k.updateMatrices(q);i=k.getFrustum(),b(T,x,k.camera,q,this.type)}k.isPointLightShadow!==!0&&this.type===Gr&&v(k,x),k.needsUpdate=!1}m=this.type,_.needsUpdate=!1,t.setRenderTarget(E,V,D)};function v(C,T){const x=e.update(M);d.defines.VSM_SAMPLES!==C.blurSamples&&(d.defines.VSM_SAMPLES=C.blurSamples,p.defines.VSM_SAMPLES=C.blurSamples,d.needsUpdate=!0,p.needsUpdate=!0),C.mapPass===null&&(C.mapPass=new ci(s.x,s.y,{format:Ds,type:Fi})),d.uniforms.shadow_pass.value=C.map.depthTexture,d.uniforms.resolution.value=C.mapSize,d.uniforms.radius.value=C.radius,t.setRenderTarget(C.mapPass),t.clear(),t.renderBufferDirect(T,null,x,d,M,null),p.uniforms.shadow_pass.value=C.mapPass.texture,p.uniforms.resolution.value=C.mapSize,p.uniforms.radius.value=C.radius,t.setRenderTarget(C.map),t.clear(),t.renderBufferDirect(T,null,x,p,M,null)}function w(C,T,x,E){let V=null;const D=x.isPointLight===!0?C.customDistanceMaterial:C.customDepthMaterial;if(D!==void 0)V=D;else if(V=x.isPointLight===!0?l:a,t.localClippingEnabled&&T.clipShadows===!0&&Array.isArray(T.clippingPlanes)&&T.clippingPlanes.length!==0||T.displacementMap&&T.displacementScale!==0||T.alphaMap&&T.alphaTest>0||T.map&&T.alphaTest>0||T.alphaToCoverage===!0){const F=V.uuid,Z=T.uuid;let ee=c[F];ee===void 0&&(ee={},c[F]=ee);let G=ee[Z];G===void 0&&(G=V.clone(),ee[Z]=G,T.addEventListener("dispose",L)),V=G}if(V.visible=T.visible,V.wireframe=T.wireframe,E===Gr?V.side=T.shadowSide!==null?T.shadowSide:T.side:V.side=T.shadowSide!==null?T.shadowSide:f[T.side],V.alphaMap=T.alphaMap,V.alphaTest=T.alphaToCoverage===!0?.5:T.alphaTest,V.map=T.map,V.clipShadows=T.clipShadows,V.clippingPlanes=T.clippingPlanes,V.clipIntersection=T.clipIntersection,V.displacementMap=T.displacementMap,V.displacementScale=T.displacementScale,V.displacementBias=T.displacementBias,V.wireframeLinewidth=T.wireframeLinewidth,V.linewidth=T.linewidth,x.isPointLight===!0&&V.isMeshDistanceMaterial===!0){const F=t.properties.get(V);F.light=x}return V}function b(C,T,x,E,V){if(C.visible===!1)return;if(C.layers.test(T.layers)&&(C.isMesh||C.isLine||C.isPoints)&&(C.castShadow||C.receiveShadow&&V===Gr)&&(!C.frustumCulled||i.intersectsObject(C))){C.modelViewMatrix.multiplyMatrices(x.matrixWorldInverse,C.matrixWorld);const Z=e.update(C),ee=C.material;if(Array.isArray(ee)){const G=Z.groups;for(let q=0,k=G.length;q<k;q++){const I=G[q],R=ee[I.materialIndex];if(R&&R.visible){const re=w(C,R,E,V);C.onBeforeShadow(t,C,T,x,Z,re,I),t.renderBufferDirect(x,null,Z,re,C,I),C.onAfterShadow(t,C,T,x,Z,re,I)}}}else if(ee.visible){const G=w(C,ee,E,V);C.onBeforeShadow(t,C,T,x,Z,G,null),t.renderBufferDirect(x,null,Z,G,C,null),C.onAfterShadow(t,C,T,x,Z,G,null)}}const F=C.children;for(let Z=0,ee=F.length;Z<ee;Z++)b(F[Z],T,x,E,V)}function L(C){C.target.removeEventListener("dispose",L);for(const x in c){const E=c[x],V=C.target.uuid;V in E&&(E[V].dispose(),delete E[V])}}}function GT(t,e){function n(){let W=!1;const Re=new Bt;let ve=null;const Be=new Bt(0,0,0,0);return{setMask:function(Pe){ve!==Pe&&!W&&(t.colorMask(Pe,Pe,Pe,Pe),ve=Pe)},setLocked:function(Pe){W=Pe},setClear:function(Pe,ye,qe,at,zt){zt===!0&&(Pe*=at,ye*=at,qe*=at),Re.set(Pe,ye,qe,at),Be.equals(Re)===!1&&(t.clearColor(Pe,ye,qe,at),Be.copy(Re))},reset:function(){W=!1,ve=null,Be.set(-1,0,0,0)}}}function i(){let W=!1,Re=!1,ve=null,Be=null,Pe=null;return{setReversed:function(ye){if(Re!==ye){const qe=e.get("EXT_clip_control");ye?qe.clipControlEXT(qe.LOWER_LEFT_EXT,qe.ZERO_TO_ONE_EXT):qe.clipControlEXT(qe.LOWER_LEFT_EXT,qe.NEGATIVE_ONE_TO_ONE_EXT),Re=ye;const at=Pe;Pe=null,this.setClear(at)}},getReversed:function(){return Re},setTest:function(ye){ye?z(t.DEPTH_TEST):Q(t.DEPTH_TEST)},setMask:function(ye){ve!==ye&&!W&&(t.depthMask(ye),ve=ye)},setFunc:function(ye){if(Re&&(ye=iM[ye]),Be!==ye){switch(ye){case Mc:t.depthFunc(t.NEVER);break;case yc:t.depthFunc(t.ALWAYS);break;case bc:t.depthFunc(t.LESS);break;case vr:t.depthFunc(t.LEQUAL);break;case Ec:t.depthFunc(t.EQUAL);break;case Tc:t.depthFunc(t.GEQUAL);break;case Ac:t.depthFunc(t.GREATER);break;case wc:t.depthFunc(t.NOTEQUAL);break;default:t.depthFunc(t.LEQUAL)}Be=ye}},setLocked:function(ye){W=ye},setClear:function(ye){Pe!==ye&&(Pe=ye,Re&&(ye=1-ye),t.clearDepth(ye))},reset:function(){W=!1,ve=null,Be=null,Pe=null,Re=!1}}}function s(){let W=!1,Re=null,ve=null,Be=null,Pe=null,ye=null,qe=null,at=null,zt=null;return{setTest:function(wt){W||(wt?z(t.STENCIL_TEST):Q(t.STENCIL_TEST))},setMask:function(wt){Re!==wt&&!W&&(t.stencilMask(wt),Re=wt)},setFunc:function(wt,hi,Xn){(ve!==wt||Be!==hi||Pe!==Xn)&&(t.stencilFunc(wt,hi,Xn),ve=wt,Be=hi,Pe=Xn)},setOp:function(wt,hi,Xn){(ye!==wt||qe!==hi||at!==Xn)&&(t.stencilOp(wt,hi,Xn),ye=wt,qe=hi,at=Xn)},setLocked:function(wt){W=wt},setClear:function(wt){zt!==wt&&(t.clearStencil(wt),zt=wt)},reset:function(){W=!1,Re=null,ve=null,Be=null,Pe=null,ye=null,qe=null,at=null,zt=null}}}const r=new n,o=new i,a=new s,l=new WeakMap,c=new WeakMap;let u={},f={},d={},p=new WeakMap,g=[],M=null,_=!1,m=null,v=null,w=null,b=null,L=null,C=null,T=null,x=new _t(0,0,0),E=0,V=!1,D=null,F=null,Z=null,ee=null,G=null;const q=t.getParameter(t.MAX_COMBINED_TEXTURE_IMAGE_UNITS);let k=!1,I=0;const R=t.getParameter(t.VERSION);R.indexOf("WebGL")!==-1?(I=parseFloat(/^WebGL (\d)/.exec(R)[1]),k=I>=1):R.indexOf("OpenGL ES")!==-1&&(I=parseFloat(/^OpenGL ES (\d)/.exec(R)[1]),k=I>=2);let re=null,Me={};const he=t.getParameter(t.SCISSOR_BOX),He=t.getParameter(t.VIEWPORT),rt=new Bt().fromArray(he),Ke=new Bt().fromArray(He);function H(W,Re,ve,Be){const Pe=new Uint8Array(4),ye=t.createTexture();t.bindTexture(W,ye),t.texParameteri(W,t.TEXTURE_MIN_FILTER,t.NEAREST),t.texParameteri(W,t.TEXTURE_MAG_FILTER,t.NEAREST);for(let qe=0;qe<ve;qe++)W===t.TEXTURE_3D||W===t.TEXTURE_2D_ARRAY?t.texImage3D(Re,0,t.RGBA,1,1,Be,0,t.RGBA,t.UNSIGNED_BYTE,Pe):t.texImage2D(Re+qe,0,t.RGBA,1,1,0,t.RGBA,t.UNSIGNED_BYTE,Pe);return ye}const N={};N[t.TEXTURE_2D]=H(t.TEXTURE_2D,t.TEXTURE_2D,1),N[t.TEXTURE_CUBE_MAP]=H(t.TEXTURE_CUBE_MAP,t.TEXTURE_CUBE_MAP_POSITIVE_X,6),N[t.TEXTURE_2D_ARRAY]=H(t.TEXTURE_2D_ARRAY,t.TEXTURE_2D_ARRAY,1,1),N[t.TEXTURE_3D]=H(t.TEXTURE_3D,t.TEXTURE_3D,1,1),r.setClear(0,0,0,1),o.setClear(1),a.setClear(0),z(t.DEPTH_TEST),o.setFunc(vr),fe(!1),me(Sf),z(t.CULL_FACE),J(Ii);function z(W){u[W]!==!0&&(t.enable(W),u[W]=!0)}function Q(W){u[W]!==!1&&(t.disable(W),u[W]=!1)}function xe(W,Re){return d[W]!==Re?(t.bindFramebuffer(W,Re),d[W]=Re,W===t.DRAW_FRAMEBUFFER&&(d[t.FRAMEBUFFER]=Re),W===t.FRAMEBUFFER&&(d[t.DRAW_FRAMEBUFFER]=Re),!0):!1}function be(W,Re){let ve=g,Be=!1;if(W){ve=p.get(Re),ve===void 0&&(ve=[],p.set(Re,ve));const Pe=W.textures;if(ve.length!==Pe.length||ve[0]!==t.COLOR_ATTACHMENT0){for(let ye=0,qe=Pe.length;ye<qe;ye++)ve[ye]=t.COLOR_ATTACHMENT0+ye;ve.length=Pe.length,Be=!0}}else ve[0]!==t.BACK&&(ve[0]=t.BACK,Be=!0);Be&&t.drawBuffers(ve)}function Je(W){return M!==W?(t.useProgram(W),M=W,!0):!1}const P={[bs]:t.FUNC_ADD,[AS]:t.FUNC_SUBTRACT,[wS]:t.FUNC_REVERSE_SUBTRACT};P[CS]=t.MIN,P[RS]=t.MAX;const O={[PS]:t.ZERO,[IS]:t.ONE,[LS]:t.SRC_COLOR,[xc]:t.SRC_ALPHA,[BS]:t.SRC_ALPHA_SATURATE,[FS]:t.DST_COLOR,[NS]:t.DST_ALPHA,[DS]:t.ONE_MINUS_SRC_COLOR,[Sc]:t.ONE_MINUS_SRC_ALPHA,[OS]:t.ONE_MINUS_DST_COLOR,[US]:t.ONE_MINUS_DST_ALPHA,[kS]:t.CONSTANT_COLOR,[VS]:t.ONE_MINUS_CONSTANT_COLOR,[zS]:t.CONSTANT_ALPHA,[GS]:t.ONE_MINUS_CONSTANT_ALPHA};function J(W,Re,ve,Be,Pe,ye,qe,at,zt,wt){if(W===Ii){_===!0&&(Q(t.BLEND),_=!1);return}if(_===!1&&(z(t.BLEND),_=!0),W!==TS){if(W!==m||wt!==V){if((v!==bs||L!==bs)&&(t.blendEquation(t.FUNC_ADD),v=bs,L=bs),wt)switch(W){case ur:t.blendFuncSeparate(t.ONE,t.ONE_MINUS_SRC_ALPHA,t.ONE,t.ONE_MINUS_SRC_ALPHA);break;case Mf:t.blendFunc(t.ONE,t.ONE);break;case yf:t.blendFuncSeparate(t.ZERO,t.ONE_MINUS_SRC_COLOR,t.ZERO,t.ONE);break;case bf:t.blendFuncSeparate(t.DST_COLOR,t.ONE_MINUS_SRC_ALPHA,t.ZERO,t.ONE);break;default:gt("WebGLState: Invalid blending: ",W);break}else switch(W){case ur:t.blendFuncSeparate(t.SRC_ALPHA,t.ONE_MINUS_SRC_ALPHA,t.ONE,t.ONE_MINUS_SRC_ALPHA);break;case Mf:t.blendFuncSeparate(t.SRC_ALPHA,t.ONE,t.ONE,t.ONE);break;case yf:gt("WebGLState: SubtractiveBlending requires material.premultipliedAlpha = true");break;case bf:gt("WebGLState: MultiplyBlending requires material.premultipliedAlpha = true");break;default:gt("WebGLState: Invalid blending: ",W);break}w=null,b=null,C=null,T=null,x.set(0,0,0),E=0,m=W,V=wt}return}Pe=Pe||Re,ye=ye||ve,qe=qe||Be,(Re!==v||Pe!==L)&&(t.blendEquationSeparate(P[Re],P[Pe]),v=Re,L=Pe),(ve!==w||Be!==b||ye!==C||qe!==T)&&(t.blendFuncSeparate(O[ve],O[Be],O[ye],O[qe]),w=ve,b=Be,C=ye,T=qe),(at.equals(x)===!1||zt!==E)&&(t.blendColor(at.r,at.g,at.b,zt),x.copy(at),E=zt),m=W,V=!1}function ue(W,Re){W.side===Ti?Q(t.CULL_FACE):z(t.CULL_FACE);let ve=W.side===xn;Re&&(ve=!ve),fe(ve),W.blending===ur&&W.transparent===!1?J(Ii):J(W.blending,W.blendEquation,W.blendSrc,W.blendDst,W.blendEquationAlpha,W.blendSrcAlpha,W.blendDstAlpha,W.blendColor,W.blendAlpha,W.premultipliedAlpha),o.setFunc(W.depthFunc),o.setTest(W.depthTest),o.setMask(W.depthWrite),r.setMask(W.colorWrite);const Be=W.stencilWrite;a.setTest(Be),Be&&(a.setMask(W.stencilWriteMask),a.setFunc(W.stencilFunc,W.stencilRef,W.stencilFuncMask),a.setOp(W.stencilFail,W.stencilZFail,W.stencilZPass)),U(W.polygonOffset,W.polygonOffsetFactor,W.polygonOffsetUnits),W.alphaToCoverage===!0?z(t.SAMPLE_ALPHA_TO_COVERAGE):Q(t.SAMPLE_ALPHA_TO_COVERAGE)}function fe(W){D!==W&&(W?t.frontFace(t.CW):t.frontFace(t.CCW),D=W)}function me(W){W!==yS?(z(t.CULL_FACE),W!==F&&(W===Sf?t.cullFace(t.BACK):W===bS?t.cullFace(t.FRONT):t.cullFace(t.FRONT_AND_BACK))):Q(t.CULL_FACE),F=W}function Ae(W){W!==Z&&(k&&t.lineWidth(W),Z=W)}function U(W,Re,ve){W?(z(t.POLYGON_OFFSET_FILL),(ee!==Re||G!==ve)&&(ee=Re,G=ve,o.getReversed()&&(Re=-Re),t.polygonOffset(Re,ve))):Q(t.POLYGON_OFFSET_FILL)}function j(W){W?z(t.SCISSOR_TEST):Q(t.SCISSOR_TEST)}function ie(W){W===void 0&&(W=t.TEXTURE0+q-1),re!==W&&(t.activeTexture(W),re=W)}function Ce(W,Re,ve){ve===void 0&&(re===null?ve=t.TEXTURE0+q-1:ve=re);let Be=Me[ve];Be===void 0&&(Be={type:void 0,texture:void 0},Me[ve]=Be),(Be.type!==W||Be.texture!==Re)&&(re!==ve&&(t.activeTexture(ve),re=ve),t.bindTexture(W,Re||N[W]),Be.type=W,Be.texture=Re)}function oe(){const W=Me[re];W!==void 0&&W.type!==void 0&&(t.bindTexture(W.type,null),W.type=void 0,W.texture=void 0)}function De(){try{t.compressedTexImage2D(...arguments)}catch(W){gt("WebGLState:",W)}}function A(){try{t.compressedTexImage3D(...arguments)}catch(W){gt("WebGLState:",W)}}function S(){try{t.texSubImage2D(...arguments)}catch(W){gt("WebGLState:",W)}}function $(){try{t.texSubImage3D(...arguments)}catch(W){gt("WebGLState:",W)}}function ce(){try{t.compressedTexSubImage2D(...arguments)}catch(W){gt("WebGLState:",W)}}function ge(){try{t.compressedTexSubImage3D(...arguments)}catch(W){gt("WebGLState:",W)}}function Se(){try{t.texStorage2D(...arguments)}catch(W){gt("WebGLState:",W)}}function Ee(){try{t.texStorage3D(...arguments)}catch(W){gt("WebGLState:",W)}}function de(){try{t.texImage2D(...arguments)}catch(W){gt("WebGLState:",W)}}function _e(){try{t.texImage3D(...arguments)}catch(W){gt("WebGLState:",W)}}function Ne(W){return f[W]!==void 0?f[W]:t.getParameter(W)}function Le(W,Re){f[W]!==Re&&(t.pixelStorei(W,Re),f[W]=Re)}function Te(W){rt.equals(W)===!1&&(t.scissor(W.x,W.y,W.z,W.w),rt.copy(W))}function we(W){Ke.equals(W)===!1&&(t.viewport(W.x,W.y,W.z,W.w),Ke.copy(W))}function nt(W,Re){let ve=c.get(Re);ve===void 0&&(ve=new WeakMap,c.set(Re,ve));let Be=ve.get(W);Be===void 0&&(Be=t.getUniformBlockIndex(Re,W.name),ve.set(W,Be))}function ct(W,Re){const Be=c.get(Re).get(W);l.get(Re)!==Be&&(t.uniformBlockBinding(Re,Be,W.__bindingPointIndex),l.set(Re,Be))}function vt(){t.disable(t.BLEND),t.disable(t.CULL_FACE),t.disable(t.DEPTH_TEST),t.disable(t.POLYGON_OFFSET_FILL),t.disable(t.SCISSOR_TEST),t.disable(t.STENCIL_TEST),t.disable(t.SAMPLE_ALPHA_TO_COVERAGE),t.blendEquation(t.FUNC_ADD),t.blendFunc(t.ONE,t.ZERO),t.blendFuncSeparate(t.ONE,t.ZERO,t.ONE,t.ZERO),t.blendColor(0,0,0,0),t.colorMask(!0,!0,!0,!0),t.clearColor(0,0,0,0),t.depthMask(!0),t.depthFunc(t.LESS),o.setReversed(!1),t.clearDepth(1),t.stencilMask(4294967295),t.stencilFunc(t.ALWAYS,0,4294967295),t.stencilOp(t.KEEP,t.KEEP,t.KEEP),t.clearStencil(0),t.cullFace(t.BACK),t.frontFace(t.CCW),t.polygonOffset(0,0),t.activeTexture(t.TEXTURE0),t.bindFramebuffer(t.FRAMEBUFFER,null),t.bindFramebuffer(t.DRAW_FRAMEBUFFER,null),t.bindFramebuffer(t.READ_FRAMEBUFFER,null),t.useProgram(null),t.lineWidth(1),t.scissor(0,0,t.canvas.width,t.canvas.height),t.viewport(0,0,t.canvas.width,t.canvas.height),t.pixelStorei(t.PACK_ALIGNMENT,4),t.pixelStorei(t.UNPACK_ALIGNMENT,4),t.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,!1),t.pixelStorei(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!1),t.pixelStorei(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,t.BROWSER_DEFAULT_WEBGL),t.pixelStorei(t.PACK_ROW_LENGTH,0),t.pixelStorei(t.PACK_SKIP_PIXELS,0),t.pixelStorei(t.PACK_SKIP_ROWS,0),t.pixelStorei(t.UNPACK_ROW_LENGTH,0),t.pixelStorei(t.UNPACK_IMAGE_HEIGHT,0),t.pixelStorei(t.UNPACK_SKIP_PIXELS,0),t.pixelStorei(t.UNPACK_SKIP_ROWS,0),t.pixelStorei(t.UNPACK_SKIP_IMAGES,0),u={},f={},re=null,Me={},d={},p=new WeakMap,g=[],M=null,_=!1,m=null,v=null,w=null,b=null,L=null,C=null,T=null,x=new _t(0,0,0),E=0,V=!1,D=null,F=null,Z=null,ee=null,G=null,rt.set(0,0,t.canvas.width,t.canvas.height),Ke.set(0,0,t.canvas.width,t.canvas.height),r.reset(),o.reset(),a.reset()}return{buffers:{color:r,depth:o,stencil:a},enable:z,disable:Q,bindFramebuffer:xe,drawBuffers:be,useProgram:Je,setBlending:J,setMaterial:ue,setFlipSided:fe,setCullFace:me,setLineWidth:Ae,setPolygonOffset:U,setScissorTest:j,activeTexture:ie,bindTexture:Ce,unbindTexture:oe,compressedTexImage2D:De,compressedTexImage3D:A,texImage2D:de,texImage3D:_e,pixelStorei:Le,getParameter:Ne,updateUBOMapping:nt,uniformBlockBinding:ct,texStorage2D:Se,texStorage3D:Ee,texSubImage2D:S,texSubImage3D:$,compressedTexSubImage2D:ce,compressedTexSubImage3D:ge,scissor:Te,viewport:we,reset:vt}}function HT(t,e,n,i,s,r,o){const a=e.has("WEBGL_multisampled_render_to_texture")?e.get("WEBGL_multisampled_render_to_texture"):null,l=typeof navigator>"u"?!1:/OculusBrowser/g.test(navigator.userAgent),c=new xt,u=new WeakMap,f=new Set;let d;const p=new WeakMap;let g=!1;try{g=typeof OffscreenCanvas<"u"&&new OffscreenCanvas(1,1).getContext("2d")!==null}catch{}function M(A,S){return g?new OffscreenCanvas(A,S):Ea("canvas")}function _(A,S,$){let ce=1;const ge=De(A);if((ge.width>$||ge.height>$)&&(ce=$/Math.max(ge.width,ge.height)),ce<1)if(typeof HTMLImageElement<"u"&&A instanceof HTMLImageElement||typeof HTMLCanvasElement<"u"&&A instanceof HTMLCanvasElement||typeof ImageBitmap<"u"&&A instanceof ImageBitmap||typeof VideoFrame<"u"&&A instanceof VideoFrame){const Se=Math.floor(ce*ge.width),Ee=Math.floor(ce*ge.height);d===void 0&&(d=M(Se,Ee));const de=S?M(Se,Ee):d;return de.width=Se,de.height=Ee,de.getContext("2d").drawImage(A,0,0,Se,Ee),tt("WebGLRenderer: Texture has been resized from ("+ge.width+"x"+ge.height+") to ("+Se+"x"+Ee+")."),de}else return"data"in A&&tt("WebGLRenderer: Image in DataTexture is too big ("+ge.width+"x"+ge.height+")."),A;return A}function m(A){return A.generateMipmaps}function v(A){t.generateMipmap(A)}function w(A){return A.isWebGLCubeRenderTarget?t.TEXTURE_CUBE_MAP:A.isWebGL3DRenderTarget?t.TEXTURE_3D:A.isWebGLArrayRenderTarget||A.isCompressedArrayTexture?t.TEXTURE_2D_ARRAY:t.TEXTURE_2D}function b(A,S,$,ce,ge,Se=!1){if(A!==null){if(t[A]!==void 0)return t[A];tt("WebGLRenderer: Attempt to use non-existing WebGL internal format '"+A+"'")}let Ee;ce&&(Ee=e.get("EXT_texture_norm16"),Ee||tt("WebGLRenderer: Unable to use normalized textures without EXT_texture_norm16 extension"));let de=S;if(S===t.RED&&($===t.FLOAT&&(de=t.R32F),$===t.HALF_FLOAT&&(de=t.R16F),$===t.UNSIGNED_BYTE&&(de=t.R8),$===t.UNSIGNED_SHORT&&Ee&&(de=Ee.R16_EXT),$===t.SHORT&&Ee&&(de=Ee.R16_SNORM_EXT)),S===t.RED_INTEGER&&($===t.UNSIGNED_BYTE&&(de=t.R8UI),$===t.UNSIGNED_SHORT&&(de=t.R16UI),$===t.UNSIGNED_INT&&(de=t.R32UI),$===t.BYTE&&(de=t.R8I),$===t.SHORT&&(de=t.R16I),$===t.INT&&(de=t.R32I)),S===t.RG&&($===t.FLOAT&&(de=t.RG32F),$===t.HALF_FLOAT&&(de=t.RG16F),$===t.UNSIGNED_BYTE&&(de=t.RG8),$===t.UNSIGNED_SHORT&&Ee&&(de=Ee.RG16_EXT),$===t.SHORT&&Ee&&(de=Ee.RG16_SNORM_EXT)),S===t.RG_INTEGER&&($===t.UNSIGNED_BYTE&&(de=t.RG8UI),$===t.UNSIGNED_SHORT&&(de=t.RG16UI),$===t.UNSIGNED_INT&&(de=t.RG32UI),$===t.BYTE&&(de=t.RG8I),$===t.SHORT&&(de=t.RG16I),$===t.INT&&(de=t.RG32I)),S===t.RGB_INTEGER&&($===t.UNSIGNED_BYTE&&(de=t.RGB8UI),$===t.UNSIGNED_SHORT&&(de=t.RGB16UI),$===t.UNSIGNED_INT&&(de=t.RGB32UI),$===t.BYTE&&(de=t.RGB8I),$===t.SHORT&&(de=t.RGB16I),$===t.INT&&(de=t.RGB32I)),S===t.RGBA_INTEGER&&($===t.UNSIGNED_BYTE&&(de=t.RGBA8UI),$===t.UNSIGNED_SHORT&&(de=t.RGBA16UI),$===t.UNSIGNED_INT&&(de=t.RGBA32UI),$===t.BYTE&&(de=t.RGBA8I),$===t.SHORT&&(de=t.RGBA16I),$===t.INT&&(de=t.RGBA32I)),S===t.RGB&&($===t.UNSIGNED_SHORT&&Ee&&(de=Ee.RGB16_EXT),$===t.SHORT&&Ee&&(de=Ee.RGB16_SNORM_EXT),$===t.UNSIGNED_INT_5_9_9_9_REV&&(de=t.RGB9_E5),$===t.UNSIGNED_INT_10F_11F_11F_REV&&(de=t.R11F_G11F_B10F)),S===t.RGBA){const _e=Se?ba:ht.getTransfer(ge);$===t.FLOAT&&(de=t.RGBA32F),$===t.HALF_FLOAT&&(de=t.RGBA16F),$===t.UNSIGNED_BYTE&&(de=_e===Tt?t.SRGB8_ALPHA8:t.RGBA8),$===t.UNSIGNED_SHORT&&Ee&&(de=Ee.RGBA16_EXT),$===t.SHORT&&Ee&&(de=Ee.RGBA16_SNORM_EXT),$===t.UNSIGNED_SHORT_4_4_4_4&&(de=t.RGBA4),$===t.UNSIGNED_SHORT_5_5_5_1&&(de=t.RGB5_A1)}return(de===t.R16F||de===t.R32F||de===t.RG16F||de===t.RG32F||de===t.RGBA16F||de===t.RGBA32F)&&e.get("EXT_color_buffer_float"),de}function L(A,S){let $;return A?S===null||S===di||S===mo?$=t.DEPTH24_STENCIL8:S===ri?$=t.DEPTH32F_STENCIL8:S===po&&($=t.DEPTH24_STENCIL8,tt("DepthTexture: 16 bit depth attachment is not supported with stencil. Using 24-bit attachment.")):S===null||S===di||S===mo?$=t.DEPTH_COMPONENT24:S===ri?$=t.DEPTH_COMPONENT32F:S===po&&($=t.DEPTH_COMPONENT16),$}function C(A,S){return m(A)===!0||A.isFramebufferTexture&&A.minFilter!==en&&A.minFilter!==ln?Math.log2(Math.max(S.width,S.height))+1:A.mipmaps!==void 0&&A.mipmaps.length>0?A.mipmaps.length:A.isCompressedTexture&&Array.isArray(A.image)?S.mipmaps.length:1}function T(A){const S=A.target;S.removeEventListener("dispose",T),E(S),S.isVideoTexture&&u.delete(S),S.isHTMLTexture&&f.delete(S)}function x(A){const S=A.target;S.removeEventListener("dispose",x),D(S)}function E(A){const S=i.get(A);if(S.__webglInit===void 0)return;const $=A.source,ce=p.get($);if(ce){const ge=ce[S.__cacheKey];ge.usedTimes--,ge.usedTimes===0&&V(A),Object.keys(ce).length===0&&p.delete($)}i.remove(A)}function V(A){const S=i.get(A);t.deleteTexture(S.__webglTexture);const $=A.source,ce=p.get($);delete ce[S.__cacheKey],o.memory.textures--}function D(A){const S=i.get(A);if(A.depthTexture&&(A.depthTexture.dispose(),i.remove(A.depthTexture)),A.isWebGLCubeRenderTarget)for(let ce=0;ce<6;ce++){if(Array.isArray(S.__webglFramebuffer[ce]))for(let ge=0;ge<S.__webglFramebuffer[ce].length;ge++)t.deleteFramebuffer(S.__webglFramebuffer[ce][ge]);else t.deleteFramebuffer(S.__webglFramebuffer[ce]);S.__webglDepthbuffer&&t.deleteRenderbuffer(S.__webglDepthbuffer[ce])}else{if(Array.isArray(S.__webglFramebuffer))for(let ce=0;ce<S.__webglFramebuffer.length;ce++)t.deleteFramebuffer(S.__webglFramebuffer[ce]);else t.deleteFramebuffer(S.__webglFramebuffer);if(S.__webglDepthbuffer&&t.deleteRenderbuffer(S.__webglDepthbuffer),S.__webglMultisampledFramebuffer&&t.deleteFramebuffer(S.__webglMultisampledFramebuffer),S.__webglColorRenderbuffer)for(let ce=0;ce<S.__webglColorRenderbuffer.length;ce++)S.__webglColorRenderbuffer[ce]&&t.deleteRenderbuffer(S.__webglColorRenderbuffer[ce]);S.__webglDepthRenderbuffer&&t.deleteRenderbuffer(S.__webglDepthRenderbuffer)}const $=A.textures;for(let ce=0,ge=$.length;ce<ge;ce++){const Se=i.get($[ce]);Se.__webglTexture&&(t.deleteTexture(Se.__webglTexture),o.memory.textures--),i.remove($[ce])}i.remove(A)}let F=0;function Z(){F=0}function ee(){return F}function G(A){F=A}function q(){const A=F;return A>=s.maxTextures&&tt("WebGLTextures: Trying to use "+A+" texture units while this GPU supports only "+s.maxTextures),F+=1,A}function k(A){const S=[];return S.push(A.wrapS),S.push(A.wrapT),S.push(A.wrapR||0),S.push(A.magFilter),S.push(A.minFilter),S.push(A.anisotropy),S.push(A.internalFormat),S.push(A.format),S.push(A.type),S.push(A.generateMipmaps),S.push(A.premultiplyAlpha),S.push(A.flipY),S.push(A.unpackAlignment),S.push(A.colorSpace),S.join()}function I(A,S){const $=i.get(A);if(A.isVideoTexture&&Ce(A),A.isRenderTargetTexture===!1&&A.isExternalTexture!==!0&&A.version>0&&$.__version!==A.version){const ce=A.image;if(ce===null)tt("WebGLRenderer: Texture marked for update but no image data found.");else if(ce.complete===!1)tt("WebGLRenderer: Texture marked for update but image is incomplete");else{Q($,A,S);return}}else A.isExternalTexture&&($.__webglTexture=A.sourceTexture?A.sourceTexture:null);n.bindTexture(t.TEXTURE_2D,$.__webglTexture,t.TEXTURE0+S)}function R(A,S){const $=i.get(A);if(A.isRenderTargetTexture===!1&&A.version>0&&$.__version!==A.version){Q($,A,S);return}else A.isExternalTexture&&($.__webglTexture=A.sourceTexture?A.sourceTexture:null);n.bindTexture(t.TEXTURE_2D_ARRAY,$.__webglTexture,t.TEXTURE0+S)}function re(A,S){const $=i.get(A);if(A.isRenderTargetTexture===!1&&A.version>0&&$.__version!==A.version){Q($,A,S);return}n.bindTexture(t.TEXTURE_3D,$.__webglTexture,t.TEXTURE0+S)}function Me(A,S){const $=i.get(A);if(A.isCubeDepthTexture!==!0&&A.version>0&&$.__version!==A.version){xe($,A,S);return}n.bindTexture(t.TEXTURE_CUBE_MAP,$.__webglTexture,t.TEXTURE0+S)}const he={[Cc]:t.REPEAT,[wi]:t.CLAMP_TO_EDGE,[Rc]:t.MIRRORED_REPEAT},He={[en]:t.NEAREST,[$S]:t.NEAREST_MIPMAP_NEAREST,[Io]:t.NEAREST_MIPMAP_LINEAR,[ln]:t.LINEAR,[Sl]:t.LINEAR_MIPMAP_NEAREST,[As]:t.LINEAR_MIPMAP_LINEAR},rt={[YS]:t.NEVER,[QS]:t.ALWAYS,[jS]:t.LESS,[zu]:t.LEQUAL,[KS]:t.EQUAL,[Gu]:t.GEQUAL,[ZS]:t.GREATER,[JS]:t.NOTEQUAL};function Ke(A,S){if(S.type===ri&&e.has("OES_texture_float_linear")===!1&&(S.magFilter===ln||S.magFilter===Sl||S.magFilter===Io||S.magFilter===As||S.minFilter===ln||S.minFilter===Sl||S.minFilter===Io||S.minFilter===As)&&tt("WebGLRenderer: Unable to use linear filtering with floating point textures. OES_texture_float_linear not supported on this device."),t.texParameteri(A,t.TEXTURE_WRAP_S,he[S.wrapS]),t.texParameteri(A,t.TEXTURE_WRAP_T,he[S.wrapT]),(A===t.TEXTURE_3D||A===t.TEXTURE_2D_ARRAY)&&t.texParameteri(A,t.TEXTURE_WRAP_R,he[S.wrapR]),t.texParameteri(A,t.TEXTURE_MAG_FILTER,He[S.magFilter]),t.texParameteri(A,t.TEXTURE_MIN_FILTER,He[S.minFilter]),S.compareFunction&&(t.texParameteri(A,t.TEXTURE_COMPARE_MODE,t.COMPARE_REF_TO_TEXTURE),t.texParameteri(A,t.TEXTURE_COMPARE_FUNC,rt[S.compareFunction])),e.has("EXT_texture_filter_anisotropic")===!0){if(S.magFilter===en||S.minFilter!==Io&&S.minFilter!==As||S.type===ri&&e.has("OES_texture_float_linear")===!1)return;if(S.anisotropy>1||i.get(S).__currentAnisotropy){const $=e.get("EXT_texture_filter_anisotropic");t.texParameterf(A,$.TEXTURE_MAX_ANISOTROPY_EXT,Math.min(S.anisotropy,s.getMaxAnisotropy())),i.get(S).__currentAnisotropy=S.anisotropy}}}function H(A,S){let $=!1;A.__webglInit===void 0&&(A.__webglInit=!0,S.addEventListener("dispose",T));const ce=S.source;let ge=p.get(ce);ge===void 0&&(ge={},p.set(ce,ge));const Se=k(S);if(Se!==A.__cacheKey){ge[Se]===void 0&&(ge[Se]={texture:t.createTexture(),usedTimes:0},o.memory.textures++,$=!0),ge[Se].usedTimes++;const Ee=ge[A.__cacheKey];Ee!==void 0&&(ge[A.__cacheKey].usedTimes--,Ee.usedTimes===0&&V(S)),A.__cacheKey=Se,A.__webglTexture=ge[Se].texture}return $}function N(A,S,$){return Math.floor(Math.floor(A/$)/S)}function z(A,S,$,ce){const Se=A.updateRanges;if(Se.length===0)n.texSubImage2D(t.TEXTURE_2D,0,0,0,S.width,S.height,$,ce,S.data);else{Se.sort((Le,Te)=>Le.start-Te.start);let Ee=0;for(let Le=1;Le<Se.length;Le++){const Te=Se[Ee],we=Se[Le],nt=Te.start+Te.count,ct=N(we.start,S.width,4),vt=N(Te.start,S.width,4);we.start<=nt+1&&ct===vt&&N(we.start+we.count-1,S.width,4)===ct?Te.count=Math.max(Te.count,we.start+we.count-Te.start):(++Ee,Se[Ee]=we)}Se.length=Ee+1;const de=n.getParameter(t.UNPACK_ROW_LENGTH),_e=n.getParameter(t.UNPACK_SKIP_PIXELS),Ne=n.getParameter(t.UNPACK_SKIP_ROWS);n.pixelStorei(t.UNPACK_ROW_LENGTH,S.width);for(let Le=0,Te=Se.length;Le<Te;Le++){const we=Se[Le],nt=Math.floor(we.start/4),ct=Math.ceil(we.count/4),vt=nt%S.width,W=Math.floor(nt/S.width),Re=ct,ve=1;n.pixelStorei(t.UNPACK_SKIP_PIXELS,vt),n.pixelStorei(t.UNPACK_SKIP_ROWS,W),n.texSubImage2D(t.TEXTURE_2D,0,vt,W,Re,ve,$,ce,S.data)}A.clearUpdateRanges(),n.pixelStorei(t.UNPACK_ROW_LENGTH,de),n.pixelStorei(t.UNPACK_SKIP_PIXELS,_e),n.pixelStorei(t.UNPACK_SKIP_ROWS,Ne)}}function Q(A,S,$){let ce=t.TEXTURE_2D;(S.isDataArrayTexture||S.isCompressedArrayTexture)&&(ce=t.TEXTURE_2D_ARRAY),S.isData3DTexture&&(ce=t.TEXTURE_3D);const ge=H(A,S),Se=S.source;n.bindTexture(ce,A.__webglTexture,t.TEXTURE0+$);const Ee=i.get(Se);if(Se.version!==Ee.__version||ge===!0){if(n.activeTexture(t.TEXTURE0+$),(typeof ImageBitmap<"u"&&S.image instanceof ImageBitmap)===!1){const ve=ht.getPrimaries(ht.workingColorSpace),Be=S.colorSpace===is?null:ht.getPrimaries(S.colorSpace),Pe=S.colorSpace===is||ve===Be?t.NONE:t.BROWSER_DEFAULT_WEBGL;n.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,S.flipY),n.pixelStorei(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,S.premultiplyAlpha),n.pixelStorei(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,Pe)}n.pixelStorei(t.UNPACK_ALIGNMENT,S.unpackAlignment);let _e=_(S.image,!1,s.maxTextureSize);_e=oe(S,_e);const Ne=r.convert(S.format,S.colorSpace),Le=r.convert(S.type);let Te=b(S.internalFormat,Ne,Le,S.normalized,S.colorSpace,S.isVideoTexture);Ke(ce,S);let we;const nt=S.mipmaps,ct=S.isVideoTexture!==!0,vt=Ee.__version===void 0||ge===!0,W=Se.dataReady,Re=C(S,_e);if(S.isDepthTexture)Te=L(S.format===ws,S.type),vt&&(ct?n.texStorage2D(t.TEXTURE_2D,1,Te,_e.width,_e.height):n.texImage2D(t.TEXTURE_2D,0,Te,_e.width,_e.height,0,Ne,Le,null));else if(S.isDataTexture)if(nt.length>0){ct&&vt&&n.texStorage2D(t.TEXTURE_2D,Re,Te,nt[0].width,nt[0].height);for(let ve=0,Be=nt.length;ve<Be;ve++)we=nt[ve],ct?W&&n.texSubImage2D(t.TEXTURE_2D,ve,0,0,we.width,we.height,Ne,Le,we.data):n.texImage2D(t.TEXTURE_2D,ve,Te,we.width,we.height,0,Ne,Le,we.data);S.generateMipmaps=!1}else ct?(vt&&n.texStorage2D(t.TEXTURE_2D,Re,Te,_e.width,_e.height),W&&z(S,_e,Ne,Le)):n.texImage2D(t.TEXTURE_2D,0,Te,_e.width,_e.height,0,Ne,Le,_e.data);else if(S.isCompressedTexture)if(S.isCompressedArrayTexture){ct&&vt&&n.texStorage3D(t.TEXTURE_2D_ARRAY,Re,Te,nt[0].width,nt[0].height,_e.depth);for(let ve=0,Be=nt.length;ve<Be;ve++)if(we=nt[ve],S.format!==Bn)if(Ne!==null)if(ct){if(W)if(S.layerUpdates.size>0){const Pe=Kf(we.width,we.height,S.format,S.type);for(const ye of S.layerUpdates){const qe=we.data.subarray(ye*Pe/we.data.BYTES_PER_ELEMENT,(ye+1)*Pe/we.data.BYTES_PER_ELEMENT);n.compressedTexSubImage3D(t.TEXTURE_2D_ARRAY,ve,0,0,ye,we.width,we.height,1,Ne,qe)}S.clearLayerUpdates()}else n.compressedTexSubImage3D(t.TEXTURE_2D_ARRAY,ve,0,0,0,we.width,we.height,_e.depth,Ne,we.data)}else n.compressedTexImage3D(t.TEXTURE_2D_ARRAY,ve,Te,we.width,we.height,_e.depth,0,we.data,0,0);else tt("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()");else ct?W&&n.texSubImage3D(t.TEXTURE_2D_ARRAY,ve,0,0,0,we.width,we.height,_e.depth,Ne,Le,we.data):n.texImage3D(t.TEXTURE_2D_ARRAY,ve,Te,we.width,we.height,_e.depth,0,Ne,Le,we.data)}else{ct&&vt&&n.texStorage2D(t.TEXTURE_2D,Re,Te,nt[0].width,nt[0].height);for(let ve=0,Be=nt.length;ve<Be;ve++)we=nt[ve],S.format!==Bn?Ne!==null?ct?W&&n.compressedTexSubImage2D(t.TEXTURE_2D,ve,0,0,we.width,we.height,Ne,we.data):n.compressedTexImage2D(t.TEXTURE_2D,ve,Te,we.width,we.height,0,we.data):tt("WebGLRenderer: Attempt to load unsupported compressed texture format in .uploadTexture()"):ct?W&&n.texSubImage2D(t.TEXTURE_2D,ve,0,0,we.width,we.height,Ne,Le,we.data):n.texImage2D(t.TEXTURE_2D,ve,Te,we.width,we.height,0,Ne,Le,we.data)}else if(S.isDataArrayTexture)if(ct){if(vt&&n.texStorage3D(t.TEXTURE_2D_ARRAY,Re,Te,_e.width,_e.height,_e.depth),W)if(S.layerUpdates.size>0){const ve=Kf(_e.width,_e.height,S.format,S.type);for(const Be of S.layerUpdates){const Pe=_e.data.subarray(Be*ve/_e.data.BYTES_PER_ELEMENT,(Be+1)*ve/_e.data.BYTES_PER_ELEMENT);n.texSubImage3D(t.TEXTURE_2D_ARRAY,0,0,0,Be,_e.width,_e.height,1,Ne,Le,Pe)}S.clearLayerUpdates()}else n.texSubImage3D(t.TEXTURE_2D_ARRAY,0,0,0,0,_e.width,_e.height,_e.depth,Ne,Le,_e.data)}else n.texImage3D(t.TEXTURE_2D_ARRAY,0,Te,_e.width,_e.height,_e.depth,0,Ne,Le,_e.data);else if(S.isData3DTexture)ct?(vt&&n.texStorage3D(t.TEXTURE_3D,Re,Te,_e.width,_e.height,_e.depth),W&&n.texSubImage3D(t.TEXTURE_3D,0,0,0,0,_e.width,_e.height,_e.depth,Ne,Le,_e.data)):n.texImage3D(t.TEXTURE_3D,0,Te,_e.width,_e.height,_e.depth,0,Ne,Le,_e.data);else if(S.isFramebufferTexture){if(vt)if(ct)n.texStorage2D(t.TEXTURE_2D,Re,Te,_e.width,_e.height);else{let ve=_e.width,Be=_e.height;for(let Pe=0;Pe<Re;Pe++)n.texImage2D(t.TEXTURE_2D,Pe,Te,ve,Be,0,Ne,Le,null),ve>>=1,Be>>=1}}else if(S.isHTMLTexture){if("texElementImage2D"in t){const ve=t.canvas;if(ve.hasAttribute("layoutsubtree")||ve.setAttribute("layoutsubtree","true"),_e.parentNode!==ve){ve.appendChild(_e),f.add(S),ve.onpaint=at=>{const zt=at.changedElements;for(const wt of f)zt.includes(wt.image)&&(wt.needsUpdate=!0)},ve.requestPaint();return}const Be=0,Pe=t.RGBA,ye=t.RGBA,qe=t.UNSIGNED_BYTE;t.texElementImage2D(t.TEXTURE_2D,Be,Pe,ye,qe,_e),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_MIN_FILTER,t.LINEAR),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_S,t.CLAMP_TO_EDGE),t.texParameteri(t.TEXTURE_2D,t.TEXTURE_WRAP_T,t.CLAMP_TO_EDGE)}}else if(nt.length>0){if(ct&&vt){const ve=De(nt[0]);n.texStorage2D(t.TEXTURE_2D,Re,Te,ve.width,ve.height)}for(let ve=0,Be=nt.length;ve<Be;ve++)we=nt[ve],ct?W&&n.texSubImage2D(t.TEXTURE_2D,ve,0,0,Ne,Le,we):n.texImage2D(t.TEXTURE_2D,ve,Te,Ne,Le,we);S.generateMipmaps=!1}else if(ct){if(vt){const ve=De(_e);n.texStorage2D(t.TEXTURE_2D,Re,Te,ve.width,ve.height)}W&&n.texSubImage2D(t.TEXTURE_2D,0,0,0,Ne,Le,_e)}else n.texImage2D(t.TEXTURE_2D,0,Te,Ne,Le,_e);m(S)&&v(ce),Ee.__version=Se.version,S.onUpdate&&S.onUpdate(S)}A.__version=S.version}function xe(A,S,$){if(S.image.length!==6)return;const ce=H(A,S),ge=S.source;n.bindTexture(t.TEXTURE_CUBE_MAP,A.__webglTexture,t.TEXTURE0+$);const Se=i.get(ge);if(ge.version!==Se.__version||ce===!0){n.activeTexture(t.TEXTURE0+$);const Ee=ht.getPrimaries(ht.workingColorSpace),de=S.colorSpace===is?null:ht.getPrimaries(S.colorSpace),_e=S.colorSpace===is||Ee===de?t.NONE:t.BROWSER_DEFAULT_WEBGL;n.pixelStorei(t.UNPACK_FLIP_Y_WEBGL,S.flipY),n.pixelStorei(t.UNPACK_PREMULTIPLY_ALPHA_WEBGL,S.premultiplyAlpha),n.pixelStorei(t.UNPACK_ALIGNMENT,S.unpackAlignment),n.pixelStorei(t.UNPACK_COLORSPACE_CONVERSION_WEBGL,_e);const Ne=S.isCompressedTexture||S.image[0].isCompressedTexture,Le=S.image[0]&&S.image[0].isDataTexture,Te=[];for(let ye=0;ye<6;ye++)!Ne&&!Le?Te[ye]=_(S.image[ye],!0,s.maxCubemapSize):Te[ye]=Le?S.image[ye].image:S.image[ye],Te[ye]=oe(S,Te[ye]);const we=Te[0],nt=r.convert(S.format,S.colorSpace),ct=r.convert(S.type),vt=b(S.internalFormat,nt,ct,S.normalized,S.colorSpace),W=S.isVideoTexture!==!0,Re=Se.__version===void 0||ce===!0,ve=ge.dataReady;let Be=C(S,we);Ke(t.TEXTURE_CUBE_MAP,S);let Pe;if(Ne){W&&Re&&n.texStorage2D(t.TEXTURE_CUBE_MAP,Be,vt,we.width,we.height);for(let ye=0;ye<6;ye++){Pe=Te[ye].mipmaps;for(let qe=0;qe<Pe.length;qe++){const at=Pe[qe];S.format!==Bn?nt!==null?W?ve&&n.compressedTexSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,qe,0,0,at.width,at.height,nt,at.data):n.compressedTexImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,qe,vt,at.width,at.height,0,at.data):tt("WebGLRenderer: Attempt to load unsupported compressed texture format in .setTextureCube()"):W?ve&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,qe,0,0,at.width,at.height,nt,ct,at.data):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,qe,vt,at.width,at.height,0,nt,ct,at.data)}}}else{if(Pe=S.mipmaps,W&&Re){Pe.length>0&&Be++;const ye=De(Te[0]);n.texStorage2D(t.TEXTURE_CUBE_MAP,Be,vt,ye.width,ye.height)}for(let ye=0;ye<6;ye++)if(Le){W?ve&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,0,0,0,Te[ye].width,Te[ye].height,nt,ct,Te[ye].data):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,0,vt,Te[ye].width,Te[ye].height,0,nt,ct,Te[ye].data);for(let qe=0;qe<Pe.length;qe++){const zt=Pe[qe].image[ye].image;W?ve&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,qe+1,0,0,zt.width,zt.height,nt,ct,zt.data):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,qe+1,vt,zt.width,zt.height,0,nt,ct,zt.data)}}else{W?ve&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,0,0,0,nt,ct,Te[ye]):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,0,vt,nt,ct,Te[ye]);for(let qe=0;qe<Pe.length;qe++){const at=Pe[qe];W?ve&&n.texSubImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,qe+1,0,0,nt,ct,at.image[ye]):n.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+ye,qe+1,vt,nt,ct,at.image[ye])}}}m(S)&&v(t.TEXTURE_CUBE_MAP),Se.__version=ge.version,S.onUpdate&&S.onUpdate(S)}A.__version=S.version}function be(A,S,$,ce,ge,Se){const Ee=r.convert($.format,$.colorSpace),de=r.convert($.type),_e=b($.internalFormat,Ee,de,$.normalized,$.colorSpace),Ne=i.get(S),Le=i.get($);if(Le.__renderTarget=S,!Ne.__hasExternalTextures){const Te=Math.max(1,S.width>>Se),we=Math.max(1,S.height>>Se);ge===t.TEXTURE_3D||ge===t.TEXTURE_2D_ARRAY?n.texImage3D(ge,Se,_e,Te,we,S.depth,0,Ee,de,null):n.texImage2D(ge,Se,_e,Te,we,0,Ee,de,null)}n.bindFramebuffer(t.FRAMEBUFFER,A),ie(S)?a.framebufferTexture2DMultisampleEXT(t.FRAMEBUFFER,ce,ge,Le.__webglTexture,0,j(S)):(ge===t.TEXTURE_2D||ge>=t.TEXTURE_CUBE_MAP_POSITIVE_X&&ge<=t.TEXTURE_CUBE_MAP_NEGATIVE_Z)&&t.framebufferTexture2D(t.FRAMEBUFFER,ce,ge,Le.__webglTexture,Se),n.bindFramebuffer(t.FRAMEBUFFER,null)}function Je(A,S,$){if(t.bindRenderbuffer(t.RENDERBUFFER,A),S.depthBuffer){const ce=S.depthTexture,ge=ce&&ce.isDepthTexture?ce.type:null,Se=L(S.stencilBuffer,ge),Ee=S.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT;ie(S)?a.renderbufferStorageMultisampleEXT(t.RENDERBUFFER,j(S),Se,S.width,S.height):$?t.renderbufferStorageMultisample(t.RENDERBUFFER,j(S),Se,S.width,S.height):t.renderbufferStorage(t.RENDERBUFFER,Se,S.width,S.height),t.framebufferRenderbuffer(t.FRAMEBUFFER,Ee,t.RENDERBUFFER,A)}else{const ce=S.textures;for(let ge=0;ge<ce.length;ge++){const Se=ce[ge],Ee=r.convert(Se.format,Se.colorSpace),de=r.convert(Se.type),_e=b(Se.internalFormat,Ee,de,Se.normalized,Se.colorSpace);ie(S)?a.renderbufferStorageMultisampleEXT(t.RENDERBUFFER,j(S),_e,S.width,S.height):$?t.renderbufferStorageMultisample(t.RENDERBUFFER,j(S),_e,S.width,S.height):t.renderbufferStorage(t.RENDERBUFFER,_e,S.width,S.height)}}t.bindRenderbuffer(t.RENDERBUFFER,null)}function P(A,S,$){const ce=S.isWebGLCubeRenderTarget===!0;if(n.bindFramebuffer(t.FRAMEBUFFER,A),!(S.depthTexture&&S.depthTexture.isDepthTexture))throw new Error("renderTarget.depthTexture must be an instance of THREE.DepthTexture");const ge=i.get(S.depthTexture);if(ge.__renderTarget=S,(!ge.__webglTexture||S.depthTexture.image.width!==S.width||S.depthTexture.image.height!==S.height)&&(S.depthTexture.image.width=S.width,S.depthTexture.image.height=S.height,S.depthTexture.needsUpdate=!0),ce){if(ge.__webglInit===void 0&&(ge.__webglInit=!0,S.depthTexture.addEventListener("dispose",T)),ge.__webglTexture===void 0){ge.__webglTexture=t.createTexture(),n.bindTexture(t.TEXTURE_CUBE_MAP,ge.__webglTexture),Ke(t.TEXTURE_CUBE_MAP,S.depthTexture);const Ne=r.convert(S.depthTexture.format),Le=r.convert(S.depthTexture.type);let Te;S.depthTexture.format===Oi?Te=t.DEPTH_COMPONENT24:S.depthTexture.format===ws&&(Te=t.DEPTH24_STENCIL8);for(let we=0;we<6;we++)t.texImage2D(t.TEXTURE_CUBE_MAP_POSITIVE_X+we,0,Te,S.width,S.height,0,Ne,Le,null)}}else I(S.depthTexture,0);const Se=ge.__webglTexture,Ee=j(S),de=ce?t.TEXTURE_CUBE_MAP_POSITIVE_X+$:t.TEXTURE_2D,_e=S.depthTexture.format===ws?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT;if(S.depthTexture.format===Oi)ie(S)?a.framebufferTexture2DMultisampleEXT(t.FRAMEBUFFER,_e,de,Se,0,Ee):t.framebufferTexture2D(t.FRAMEBUFFER,_e,de,Se,0);else if(S.depthTexture.format===ws)ie(S)?a.framebufferTexture2DMultisampleEXT(t.FRAMEBUFFER,_e,de,Se,0,Ee):t.framebufferTexture2D(t.FRAMEBUFFER,_e,de,Se,0);else throw new Error("Unknown depthTexture format")}function O(A){const S=i.get(A),$=A.isWebGLCubeRenderTarget===!0;if(S.__boundDepthTexture!==A.depthTexture){const ce=A.depthTexture;if(S.__depthDisposeCallback&&S.__depthDisposeCallback(),ce){const ge=()=>{delete S.__boundDepthTexture,delete S.__depthDisposeCallback,ce.removeEventListener("dispose",ge)};ce.addEventListener("dispose",ge),S.__depthDisposeCallback=ge}S.__boundDepthTexture=ce}if(A.depthTexture&&!S.__autoAllocateDepthBuffer)if($)for(let ce=0;ce<6;ce++)P(S.__webglFramebuffer[ce],A,ce);else{const ce=A.texture.mipmaps;ce&&ce.length>0?P(S.__webglFramebuffer[0],A,0):P(S.__webglFramebuffer,A,0)}else if($){S.__webglDepthbuffer=[];for(let ce=0;ce<6;ce++)if(n.bindFramebuffer(t.FRAMEBUFFER,S.__webglFramebuffer[ce]),S.__webglDepthbuffer[ce]===void 0)S.__webglDepthbuffer[ce]=t.createRenderbuffer(),Je(S.__webglDepthbuffer[ce],A,!1);else{const ge=A.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT,Se=S.__webglDepthbuffer[ce];t.bindRenderbuffer(t.RENDERBUFFER,Se),t.framebufferRenderbuffer(t.FRAMEBUFFER,ge,t.RENDERBUFFER,Se)}}else{const ce=A.texture.mipmaps;if(ce&&ce.length>0?n.bindFramebuffer(t.FRAMEBUFFER,S.__webglFramebuffer[0]):n.bindFramebuffer(t.FRAMEBUFFER,S.__webglFramebuffer),S.__webglDepthbuffer===void 0)S.__webglDepthbuffer=t.createRenderbuffer(),Je(S.__webglDepthbuffer,A,!1);else{const ge=A.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT,Se=S.__webglDepthbuffer;t.bindRenderbuffer(t.RENDERBUFFER,Se),t.framebufferRenderbuffer(t.FRAMEBUFFER,ge,t.RENDERBUFFER,Se)}}n.bindFramebuffer(t.FRAMEBUFFER,null)}function J(A,S,$){const ce=i.get(A);S!==void 0&&be(ce.__webglFramebuffer,A,A.texture,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,0),$!==void 0&&O(A)}function ue(A){const S=A.texture,$=i.get(A),ce=i.get(S);A.addEventListener("dispose",x);const ge=A.textures,Se=A.isWebGLCubeRenderTarget===!0,Ee=ge.length>1;if(Ee||(ce.__webglTexture===void 0&&(ce.__webglTexture=t.createTexture()),ce.__version=S.version,o.memory.textures++),Se){$.__webglFramebuffer=[];for(let de=0;de<6;de++)if(S.mipmaps&&S.mipmaps.length>0){$.__webglFramebuffer[de]=[];for(let _e=0;_e<S.mipmaps.length;_e++)$.__webglFramebuffer[de][_e]=t.createFramebuffer()}else $.__webglFramebuffer[de]=t.createFramebuffer()}else{if(S.mipmaps&&S.mipmaps.length>0){$.__webglFramebuffer=[];for(let de=0;de<S.mipmaps.length;de++)$.__webglFramebuffer[de]=t.createFramebuffer()}else $.__webglFramebuffer=t.createFramebuffer();if(Ee)for(let de=0,_e=ge.length;de<_e;de++){const Ne=i.get(ge[de]);Ne.__webglTexture===void 0&&(Ne.__webglTexture=t.createTexture(),o.memory.textures++)}if(A.samples>0&&ie(A)===!1){$.__webglMultisampledFramebuffer=t.createFramebuffer(),$.__webglColorRenderbuffer=[],n.bindFramebuffer(t.FRAMEBUFFER,$.__webglMultisampledFramebuffer);for(let de=0;de<ge.length;de++){const _e=ge[de];$.__webglColorRenderbuffer[de]=t.createRenderbuffer(),t.bindRenderbuffer(t.RENDERBUFFER,$.__webglColorRenderbuffer[de]);const Ne=r.convert(_e.format,_e.colorSpace),Le=r.convert(_e.type),Te=b(_e.internalFormat,Ne,Le,_e.normalized,_e.colorSpace,A.isXRRenderTarget===!0),we=j(A);t.renderbufferStorageMultisample(t.RENDERBUFFER,we,Te,A.width,A.height),t.framebufferRenderbuffer(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0+de,t.RENDERBUFFER,$.__webglColorRenderbuffer[de])}t.bindRenderbuffer(t.RENDERBUFFER,null),A.depthBuffer&&($.__webglDepthRenderbuffer=t.createRenderbuffer(),Je($.__webglDepthRenderbuffer,A,!0)),n.bindFramebuffer(t.FRAMEBUFFER,null)}}if(Se){n.bindTexture(t.TEXTURE_CUBE_MAP,ce.__webglTexture),Ke(t.TEXTURE_CUBE_MAP,S);for(let de=0;de<6;de++)if(S.mipmaps&&S.mipmaps.length>0)for(let _e=0;_e<S.mipmaps.length;_e++)be($.__webglFramebuffer[de][_e],A,S,t.COLOR_ATTACHMENT0,t.TEXTURE_CUBE_MAP_POSITIVE_X+de,_e);else be($.__webglFramebuffer[de],A,S,t.COLOR_ATTACHMENT0,t.TEXTURE_CUBE_MAP_POSITIVE_X+de,0);m(S)&&v(t.TEXTURE_CUBE_MAP),n.unbindTexture()}else if(Ee){for(let de=0,_e=ge.length;de<_e;de++){const Ne=ge[de],Le=i.get(Ne);let Te=t.TEXTURE_2D;(A.isWebGL3DRenderTarget||A.isWebGLArrayRenderTarget)&&(Te=A.isWebGL3DRenderTarget?t.TEXTURE_3D:t.TEXTURE_2D_ARRAY),n.bindTexture(Te,Le.__webglTexture),Ke(Te,Ne),be($.__webglFramebuffer,A,Ne,t.COLOR_ATTACHMENT0+de,Te,0),m(Ne)&&v(Te)}n.unbindTexture()}else{let de=t.TEXTURE_2D;if((A.isWebGL3DRenderTarget||A.isWebGLArrayRenderTarget)&&(de=A.isWebGL3DRenderTarget?t.TEXTURE_3D:t.TEXTURE_2D_ARRAY),n.bindTexture(de,ce.__webglTexture),Ke(de,S),S.mipmaps&&S.mipmaps.length>0)for(let _e=0;_e<S.mipmaps.length;_e++)be($.__webglFramebuffer[_e],A,S,t.COLOR_ATTACHMENT0,de,_e);else be($.__webglFramebuffer,A,S,t.COLOR_ATTACHMENT0,de,0);m(S)&&v(de),n.unbindTexture()}A.depthBuffer&&O(A)}function fe(A){const S=A.textures;for(let $=0,ce=S.length;$<ce;$++){const ge=S[$];if(m(ge)){const Se=w(A),Ee=i.get(ge).__webglTexture;n.bindTexture(Se,Ee),v(Se),n.unbindTexture()}}}const me=[],Ae=[];function U(A){if(A.samples>0){if(ie(A)===!1){const S=A.textures,$=A.width,ce=A.height;let ge=t.COLOR_BUFFER_BIT;const Se=A.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT,Ee=i.get(A),de=S.length>1;if(de)for(let Ne=0;Ne<S.length;Ne++)n.bindFramebuffer(t.FRAMEBUFFER,Ee.__webglMultisampledFramebuffer),t.framebufferRenderbuffer(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0+Ne,t.RENDERBUFFER,null),n.bindFramebuffer(t.FRAMEBUFFER,Ee.__webglFramebuffer),t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0+Ne,t.TEXTURE_2D,null,0);n.bindFramebuffer(t.READ_FRAMEBUFFER,Ee.__webglMultisampledFramebuffer);const _e=A.texture.mipmaps;_e&&_e.length>0?n.bindFramebuffer(t.DRAW_FRAMEBUFFER,Ee.__webglFramebuffer[0]):n.bindFramebuffer(t.DRAW_FRAMEBUFFER,Ee.__webglFramebuffer);for(let Ne=0;Ne<S.length;Ne++){if(A.resolveDepthBuffer&&(A.depthBuffer&&(ge|=t.DEPTH_BUFFER_BIT),A.stencilBuffer&&A.resolveStencilBuffer&&(ge|=t.STENCIL_BUFFER_BIT)),de){t.framebufferRenderbuffer(t.READ_FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.RENDERBUFFER,Ee.__webglColorRenderbuffer[Ne]);const Le=i.get(S[Ne]).__webglTexture;t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0,t.TEXTURE_2D,Le,0)}t.blitFramebuffer(0,0,$,ce,0,0,$,ce,ge,t.NEAREST),l===!0&&(me.length=0,Ae.length=0,me.push(t.COLOR_ATTACHMENT0+Ne),A.depthBuffer&&A.resolveDepthBuffer===!1&&(me.push(Se),Ae.push(Se),t.invalidateFramebuffer(t.DRAW_FRAMEBUFFER,Ae)),t.invalidateFramebuffer(t.READ_FRAMEBUFFER,me))}if(n.bindFramebuffer(t.READ_FRAMEBUFFER,null),n.bindFramebuffer(t.DRAW_FRAMEBUFFER,null),de)for(let Ne=0;Ne<S.length;Ne++){n.bindFramebuffer(t.FRAMEBUFFER,Ee.__webglMultisampledFramebuffer),t.framebufferRenderbuffer(t.FRAMEBUFFER,t.COLOR_ATTACHMENT0+Ne,t.RENDERBUFFER,Ee.__webglColorRenderbuffer[Ne]);const Le=i.get(S[Ne]).__webglTexture;n.bindFramebuffer(t.FRAMEBUFFER,Ee.__webglFramebuffer),t.framebufferTexture2D(t.DRAW_FRAMEBUFFER,t.COLOR_ATTACHMENT0+Ne,t.TEXTURE_2D,Le,0)}n.bindFramebuffer(t.DRAW_FRAMEBUFFER,Ee.__webglMultisampledFramebuffer)}else if(A.depthBuffer&&A.resolveDepthBuffer===!1&&l){const S=A.stencilBuffer?t.DEPTH_STENCIL_ATTACHMENT:t.DEPTH_ATTACHMENT;t.invalidateFramebuffer(t.DRAW_FRAMEBUFFER,[S])}}}function j(A){return Math.min(s.maxSamples,A.samples)}function ie(A){const S=i.get(A);return A.samples>0&&e.has("WEBGL_multisampled_render_to_texture")===!0&&S.__useRenderToTexture!==!1}function Ce(A){const S=o.render.frame;u.get(A)!==S&&(u.set(A,S),A.update())}function oe(A,S){const $=A.colorSpace,ce=A.format,ge=A.type;return A.isCompressedTexture===!0||A.isVideoTexture===!0||$!==ya&&$!==is&&(ht.getTransfer($)===Tt?(ce!==Bn||ge!==Tn)&&tt("WebGLTextures: sRGB encoded textures have to use RGBAFormat and UnsignedByteType."):gt("WebGLTextures: Unsupported texture color space:",$)),S}function De(A){return typeof HTMLImageElement<"u"&&A instanceof HTMLImageElement?(c.width=A.naturalWidth||A.width,c.height=A.naturalHeight||A.height):typeof VideoFrame<"u"&&A instanceof VideoFrame?(c.width=A.displayWidth,c.height=A.displayHeight):(c.width=A.width,c.height=A.height),c}this.allocateTextureUnit=q,this.resetTextureUnits=Z,this.getTextureUnits=ee,this.setTextureUnits=G,this.setTexture2D=I,this.setTexture2DArray=R,this.setTexture3D=re,this.setTextureCube=Me,this.rebindTextures=J,this.setupRenderTarget=ue,this.updateRenderTargetMipmap=fe,this.updateMultisampleRenderTarget=U,this.setupDepthRenderbuffer=O,this.setupFrameBufferTexture=be,this.useMultisampledRTT=ie,this.isReversedDepthBuffer=function(){return n.buffers.depth.getReversed()}}function WT(t,e){function n(i,s=is){let r;const o=ht.getTransfer(s);if(i===Tn)return t.UNSIGNED_BYTE;if(i===Fu)return t.UNSIGNED_SHORT_4_4_4_4;if(i===Ou)return t.UNSIGNED_SHORT_5_5_5_1;if(i===Tm)return t.UNSIGNED_INT_5_9_9_9_REV;if(i===Am)return t.UNSIGNED_INT_10F_11F_11F_REV;if(i===bm)return t.BYTE;if(i===Em)return t.SHORT;if(i===po)return t.UNSIGNED_SHORT;if(i===Uu)return t.INT;if(i===di)return t.UNSIGNED_INT;if(i===ri)return t.FLOAT;if(i===Fi)return t.HALF_FLOAT;if(i===wm)return t.ALPHA;if(i===Cm)return t.RGB;if(i===Bn)return t.RGBA;if(i===Oi)return t.DEPTH_COMPONENT;if(i===ws)return t.DEPTH_STENCIL;if(i===Rm)return t.RED;if(i===Bu)return t.RED_INTEGER;if(i===Ds)return t.RG;if(i===ku)return t.RG_INTEGER;if(i===Vu)return t.RGBA_INTEGER;if(i===ra||i===oa||i===aa||i===la)if(o===Tt)if(r=e.get("WEBGL_compressed_texture_s3tc_srgb"),r!==null){if(i===ra)return r.COMPRESSED_SRGB_S3TC_DXT1_EXT;if(i===oa)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT1_EXT;if(i===aa)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT3_EXT;if(i===la)return r.COMPRESSED_SRGB_ALPHA_S3TC_DXT5_EXT}else return null;else if(r=e.get("WEBGL_compressed_texture_s3tc"),r!==null){if(i===ra)return r.COMPRESSED_RGB_S3TC_DXT1_EXT;if(i===oa)return r.COMPRESSED_RGBA_S3TC_DXT1_EXT;if(i===aa)return r.COMPRESSED_RGBA_S3TC_DXT3_EXT;if(i===la)return r.COMPRESSED_RGBA_S3TC_DXT5_EXT}else return null;if(i===Pc||i===Ic||i===Lc||i===Dc)if(r=e.get("WEBGL_compressed_texture_pvrtc"),r!==null){if(i===Pc)return r.COMPRESSED_RGB_PVRTC_4BPPV1_IMG;if(i===Ic)return r.COMPRESSED_RGB_PVRTC_2BPPV1_IMG;if(i===Lc)return r.COMPRESSED_RGBA_PVRTC_4BPPV1_IMG;if(i===Dc)return r.COMPRESSED_RGBA_PVRTC_2BPPV1_IMG}else return null;if(i===Nc||i===Uc||i===Fc||i===Oc||i===Bc||i===Sa||i===kc)if(r=e.get("WEBGL_compressed_texture_etc"),r!==null){if(i===Nc||i===Uc)return o===Tt?r.COMPRESSED_SRGB8_ETC2:r.COMPRESSED_RGB8_ETC2;if(i===Fc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ETC2_EAC:r.COMPRESSED_RGBA8_ETC2_EAC;if(i===Oc)return r.COMPRESSED_R11_EAC;if(i===Bc)return r.COMPRESSED_SIGNED_R11_EAC;if(i===Sa)return r.COMPRESSED_RG11_EAC;if(i===kc)return r.COMPRESSED_SIGNED_RG11_EAC}else return null;if(i===Vc||i===zc||i===Gc||i===Hc||i===Wc||i===$c||i===Xc||i===qc||i===Yc||i===jc||i===Kc||i===Zc||i===Jc||i===Qc)if(r=e.get("WEBGL_compressed_texture_astc"),r!==null){if(i===Vc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR:r.COMPRESSED_RGBA_ASTC_4x4_KHR;if(i===zc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_5x4_KHR:r.COMPRESSED_RGBA_ASTC_5x4_KHR;if(i===Gc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR:r.COMPRESSED_RGBA_ASTC_5x5_KHR;if(i===Hc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_6x5_KHR:r.COMPRESSED_RGBA_ASTC_6x5_KHR;if(i===Wc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR:r.COMPRESSED_RGBA_ASTC_6x6_KHR;if(i===$c)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x5_KHR:r.COMPRESSED_RGBA_ASTC_8x5_KHR;if(i===Xc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x6_KHR:r.COMPRESSED_RGBA_ASTC_8x6_KHR;if(i===qc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR:r.COMPRESSED_RGBA_ASTC_8x8_KHR;if(i===Yc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x5_KHR:r.COMPRESSED_RGBA_ASTC_10x5_KHR;if(i===jc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x6_KHR:r.COMPRESSED_RGBA_ASTC_10x6_KHR;if(i===Kc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x8_KHR:r.COMPRESSED_RGBA_ASTC_10x8_KHR;if(i===Zc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_10x10_KHR:r.COMPRESSED_RGBA_ASTC_10x10_KHR;if(i===Jc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_12x10_KHR:r.COMPRESSED_RGBA_ASTC_12x10_KHR;if(i===Qc)return o===Tt?r.COMPRESSED_SRGB8_ALPHA8_ASTC_12x12_KHR:r.COMPRESSED_RGBA_ASTC_12x12_KHR}else return null;if(i===eu||i===tu||i===nu)if(r=e.get("EXT_texture_compression_bptc"),r!==null){if(i===eu)return o===Tt?r.COMPRESSED_SRGB_ALPHA_BPTC_UNORM_EXT:r.COMPRESSED_RGBA_BPTC_UNORM_EXT;if(i===tu)return r.COMPRESSED_RGB_BPTC_SIGNED_FLOAT_EXT;if(i===nu)return r.COMPRESSED_RGB_BPTC_UNSIGNED_FLOAT_EXT}else return null;if(i===iu||i===su||i===Ma||i===ru)if(r=e.get("EXT_texture_compression_rgtc"),r!==null){if(i===iu)return r.COMPRESSED_RED_RGTC1_EXT;if(i===su)return r.COMPRESSED_SIGNED_RED_RGTC1_EXT;if(i===Ma)return r.COMPRESSED_RED_GREEN_RGTC2_EXT;if(i===ru)return r.COMPRESSED_SIGNED_RED_GREEN_RGTC2_EXT}else return null;return i===mo?t.UNSIGNED_INT_24_8:t[i]!==void 0?t[i]:null}return{convert:n}}const $T=`
void main() {

	gl_Position = vec4( position, 1.0 );

}`,XT=`
uniform sampler2DArray depthColor;
uniform float depthWidth;
uniform float depthHeight;

void main() {

	vec2 coord = vec2( gl_FragCoord.x / depthWidth, gl_FragCoord.y / depthHeight );

	if ( coord.x >= 1.0 ) {

		gl_FragDepth = texture( depthColor, vec3( coord.x - 1.0, coord.y, 1 ) ).r;

	} else {

		gl_FragDepth = texture( depthColor, vec3( coord.x, coord.y, 0 ) ).r;

	}

}`;class qT{constructor(){this.texture=null,this.mesh=null,this.depthNear=0,this.depthFar=0}init(e,n){if(this.texture===null){const i=new Om(e.texture);(e.depthNear!==n.depthNear||e.depthFar!==n.depthFar)&&(this.depthNear=e.depthNear,this.depthFar=e.depthFar),this.texture=i}}getMesh(e){if(this.texture!==null&&this.mesh===null){const n=e.cameras[0].viewport,i=new fi({vertexShader:$T,fragmentShader:XT,uniforms:{depthColor:{value:this.texture},depthWidth:{value:n.z},depthHeight:{value:n.w}}});this.mesh=new Jt(new Ya(20,20),i)}return this.mesh}reset(){this.texture=null,this.mesh=null}getDepthTexture(){return this.texture}}class YT extends Us{constructor(e,n){super();const i=this;let s=null,r=1,o=null,a="local-floor",l=1,c=null,u=null,f=null,d=null,p=null,g=null;const M=typeof XRWebGLBinding<"u",_=new qT,m={},v=n.getContextAttributes();let w=null,b=null;const L=[],C=[],T=new xt;let x=null;const E=new Dn;E.viewport=new Bt;const V=new Dn;V.viewport=new Bt;const D=[E,V],F=new sy;let Z=null,ee=null;this.cameraAutoUpdate=!0,this.enabled=!1,this.isPresenting=!1,this.getController=function(H){let N=L[H];return N===void 0&&(N=new wl,L[H]=N),N.getTargetRaySpace()},this.getControllerGrip=function(H){let N=L[H];return N===void 0&&(N=new wl,L[H]=N),N.getGripSpace()},this.getHand=function(H){let N=L[H];return N===void 0&&(N=new wl,L[H]=N),N.getHandSpace()};function G(H){const N=C.indexOf(H.inputSource);if(N===-1)return;const z=L[N];z!==void 0&&(z.update(H.inputSource,H.frame,c||o),z.dispatchEvent({type:H.type,data:H.inputSource}))}function q(){s.removeEventListener("select",G),s.removeEventListener("selectstart",G),s.removeEventListener("selectend",G),s.removeEventListener("squeeze",G),s.removeEventListener("squeezestart",G),s.removeEventListener("squeezeend",G),s.removeEventListener("end",q),s.removeEventListener("inputsourceschange",k);for(let H=0;H<L.length;H++){const N=C[H];N!==null&&(C[H]=null,L[H].disconnect(N))}Z=null,ee=null,_.reset();for(const H in m)delete m[H];e.setRenderTarget(w),p=null,d=null,f=null,s=null,b=null,Ke.stop(),i.isPresenting=!1,e.setPixelRatio(x),e.setSize(T.width,T.height,!1),i.dispatchEvent({type:"sessionend"})}this.setFramebufferScaleFactor=function(H){r=H,i.isPresenting===!0&&tt("WebXRManager: Cannot change framebuffer scale while presenting.")},this.setReferenceSpaceType=function(H){a=H,i.isPresenting===!0&&tt("WebXRManager: Cannot change reference space type while presenting.")},this.getReferenceSpace=function(){return c||o},this.setReferenceSpace=function(H){c=H},this.getBaseLayer=function(){return d!==null?d:p},this.getBinding=function(){return f===null&&M&&(f=new XRWebGLBinding(s,n)),f},this.getFrame=function(){return g},this.getSession=function(){return s},this.setSession=async function(H){if(s=H,s!==null){if(w=e.getRenderTarget(),s.addEventListener("select",G),s.addEventListener("selectstart",G),s.addEventListener("selectend",G),s.addEventListener("squeeze",G),s.addEventListener("squeezestart",G),s.addEventListener("squeezeend",G),s.addEventListener("end",q),s.addEventListener("inputsourceschange",k),v.xrCompatible!==!0&&await n.makeXRCompatible(),x=e.getPixelRatio(),e.getSize(T),M&&"createProjectionLayer"in XRWebGLBinding.prototype){let z=null,Q=null,xe=null;v.depth&&(xe=v.stencil?n.DEPTH24_STENCIL8:n.DEPTH_COMPONENT24,z=v.stencil?ws:Oi,Q=v.stencil?mo:di);const be={colorFormat:n.RGBA8,depthFormat:xe,scaleFactor:r};f=this.getBinding(),d=f.createProjectionLayer(be),s.updateRenderState({layers:[d]}),e.setPixelRatio(1),e.setSize(d.textureWidth,d.textureHeight,!1),b=new ci(d.textureWidth,d.textureHeight,{format:Bn,type:Tn,depthTexture:new Sr(d.textureWidth,d.textureHeight,Q,void 0,void 0,void 0,void 0,void 0,void 0,z),stencilBuffer:v.stencil,colorSpace:e.outputColorSpace,samples:v.antialias?4:0,resolveDepthBuffer:d.ignoreDepthValues===!1,resolveStencilBuffer:d.ignoreDepthValues===!1})}else{const z={antialias:v.antialias,alpha:!0,depth:v.depth,stencil:v.stencil,framebufferScaleFactor:r};p=new XRWebGLLayer(s,n,z),s.updateRenderState({baseLayer:p}),e.setPixelRatio(1),e.setSize(p.framebufferWidth,p.framebufferHeight,!1),b=new ci(p.framebufferWidth,p.framebufferHeight,{format:Bn,type:Tn,colorSpace:e.outputColorSpace,stencilBuffer:v.stencil,resolveDepthBuffer:p.ignoreDepthValues===!1,resolveStencilBuffer:p.ignoreDepthValues===!1})}b.isXRRenderTarget=!0,this.setFoveation(l),c=null,o=await s.requestReferenceSpace(a),Ke.setContext(s),Ke.start(),i.isPresenting=!0,i.dispatchEvent({type:"sessionstart"})}},this.getEnvironmentBlendMode=function(){if(s!==null)return s.environmentBlendMode},this.getDepthTexture=function(){return _.getDepthTexture()};function k(H){for(let N=0;N<H.removed.length;N++){const z=H.removed[N],Q=C.indexOf(z);Q>=0&&(C[Q]=null,L[Q].disconnect(z))}for(let N=0;N<H.added.length;N++){const z=H.added[N];let Q=C.indexOf(z);if(Q===-1){for(let be=0;be<L.length;be++)if(be>=C.length){C.push(z),Q=be;break}else if(C[be]===null){C[be]=z,Q=be;break}if(Q===-1)break}const xe=L[Q];xe&&xe.connect(z)}}const I=new te,R=new te;function re(H,N,z){I.setFromMatrixPosition(N.matrixWorld),R.setFromMatrixPosition(z.matrixWorld);const Q=I.distanceTo(R),xe=N.projectionMatrix.elements,be=z.projectionMatrix.elements,Je=xe[14]/(xe[10]-1),P=xe[14]/(xe[10]+1),O=(xe[9]+1)/xe[5],J=(xe[9]-1)/xe[5],ue=(xe[8]-1)/xe[0],fe=(be[8]+1)/be[0],me=Je*ue,Ae=Je*fe,U=Q/(-ue+fe),j=U*-ue;if(N.matrixWorld.decompose(H.position,H.quaternion,H.scale),H.translateX(j),H.translateZ(U),H.matrixWorld.compose(H.position,H.quaternion,H.scale),H.matrixWorldInverse.copy(H.matrixWorld).invert(),xe[10]===-1)H.projectionMatrix.copy(N.projectionMatrix),H.projectionMatrixInverse.copy(N.projectionMatrixInverse);else{const ie=Je+U,Ce=P+U,oe=me-j,De=Ae+(Q-j),A=O*P/Ce*ie,S=J*P/Ce*ie;H.projectionMatrix.makePerspective(oe,De,A,S,ie,Ce),H.projectionMatrixInverse.copy(H.projectionMatrix).invert()}}function Me(H,N){N===null?H.matrixWorld.copy(H.matrix):H.matrixWorld.multiplyMatrices(N.matrixWorld,H.matrix),H.matrixWorldInverse.copy(H.matrixWorld).invert()}this.updateCamera=function(H){if(s===null)return;let N=H.near,z=H.far;_.texture!==null&&(_.depthNear>0&&(N=_.depthNear),_.depthFar>0&&(z=_.depthFar)),F.near=V.near=E.near=N,F.far=V.far=E.far=z,(Z!==F.near||ee!==F.far)&&(s.updateRenderState({depthNear:F.near,depthFar:F.far}),Z=F.near,ee=F.far),F.layers.mask=H.layers.mask|6,E.layers.mask=F.layers.mask&-5,V.layers.mask=F.layers.mask&-3;const Q=H.parent,xe=F.cameras;Me(F,Q);for(let be=0;be<xe.length;be++)Me(xe[be],Q);xe.length===2?re(F,E,V):F.projectionMatrix.copy(E.projectionMatrix),he(H,F,Q)};function he(H,N,z){z===null?H.matrix.copy(N.matrixWorld):(H.matrix.copy(z.matrixWorld),H.matrix.invert(),H.matrix.multiply(N.matrixWorld)),H.matrix.decompose(H.position,H.quaternion,H.scale),H.updateMatrixWorld(!0),H.projectionMatrix.copy(N.projectionMatrix),H.projectionMatrixInverse.copy(N.projectionMatrixInverse),H.isPerspectiveCamera&&(H.fov=_o*2*Math.atan(1/H.projectionMatrix.elements[5]),H.zoom=1)}this.getCamera=function(){return F},this.getFoveation=function(){if(!(d===null&&p===null))return l},this.setFoveation=function(H){l=H,d!==null&&(d.fixedFoveation=H),p!==null&&p.fixedFoveation!==void 0&&(p.fixedFoveation=H)},this.hasDepthSensing=function(){return _.texture!==null},this.getDepthSensingMesh=function(){return _.getMesh(F)},this.getCameraTexture=function(H){return m[H]};let He=null;function rt(H,N){if(u=N.getViewerPose(c||o),g=N,u!==null){const z=u.views;p!==null&&(e.setRenderTargetFramebuffer(b,p.framebuffer),e.setRenderTarget(b));let Q=!1;z.length!==F.cameras.length&&(F.cameras.length=0,Q=!0);for(let P=0;P<z.length;P++){const O=z[P];let J=null;if(p!==null)J=p.getViewport(O);else{const fe=f.getViewSubImage(d,O);J=fe.viewport,P===0&&(e.setRenderTargetTextures(b,fe.colorTexture,fe.depthStencilTexture),e.setRenderTarget(b))}let ue=D[P];ue===void 0&&(ue=new Dn,ue.layers.enable(P),ue.viewport=new Bt,D[P]=ue),ue.matrix.fromArray(O.transform.matrix),ue.matrix.decompose(ue.position,ue.quaternion,ue.scale),ue.projectionMatrix.fromArray(O.projectionMatrix),ue.projectionMatrixInverse.copy(ue.projectionMatrix).invert(),ue.viewport.set(J.x,J.y,J.width,J.height),P===0&&(F.matrix.copy(ue.matrix),F.matrix.decompose(F.position,F.quaternion,F.scale)),Q===!0&&F.cameras.push(ue)}const xe=s.enabledFeatures;if(xe&&xe.includes("depth-sensing")&&s.depthUsage=="gpu-optimized"&&M){f=i.getBinding();const P=f.getDepthInformation(z[0]);P&&P.isValid&&P.texture&&_.init(P,s.renderState)}if(xe&&xe.includes("camera-access")&&M){e.state.unbindTexture(),f=i.getBinding();for(let P=0;P<z.length;P++){const O=z[P].camera;if(O){let J=m[O];J||(J=new Om,m[O]=J);const ue=f.getCameraImage(O);J.sourceTexture=ue}}}}for(let z=0;z<L.length;z++){const Q=C[z],xe=L[z];Q!==null&&xe!==void 0&&xe.update(Q,N,c||o)}He&&He(H,N),N.detectedPlanes&&i.dispatchEvent({type:"planesdetected",data:N}),g=null}const Ke=new zm;Ke.setAnimationLoop(rt),this.setAnimationLoop=function(H){He=H},this.dispose=function(){}}}const jT=new $t,Ym=new ot;Ym.set(-1,0,0,0,1,0,0,0,1);function KT(t,e){function n(_,m){_.matrixAutoUpdate===!0&&_.updateMatrix(),m.value.copy(_.matrix)}function i(_,m){m.color.getRGB(_.fogColor.value,Bm(t)),m.isFog?(_.fogNear.value=m.near,_.fogFar.value=m.far):m.isFogExp2&&(_.fogDensity.value=m.density)}function s(_,m,v,w,b){m.isNodeMaterial?m.uniformsNeedUpdate=!1:m.isMeshBasicMaterial?r(_,m):m.isMeshLambertMaterial?(r(_,m),m.envMap&&(_.envMapIntensity.value=m.envMapIntensity)):m.isMeshToonMaterial?(r(_,m),f(_,m)):m.isMeshPhongMaterial?(r(_,m),u(_,m),m.envMap&&(_.envMapIntensity.value=m.envMapIntensity)):m.isMeshStandardMaterial?(r(_,m),d(_,m),m.isMeshPhysicalMaterial&&p(_,m,b)):m.isMeshMatcapMaterial?(r(_,m),g(_,m)):m.isMeshDepthMaterial?r(_,m):m.isMeshDistanceMaterial?(r(_,m),M(_,m)):m.isMeshNormalMaterial?r(_,m):m.isLineBasicMaterial?(o(_,m),m.isLineDashedMaterial&&a(_,m)):m.isPointsMaterial?l(_,m,v,w):m.isSpriteMaterial?c(_,m):m.isShadowMaterial?(_.color.value.copy(m.color),_.opacity.value=m.opacity):m.isShaderMaterial&&(m.uniformsNeedUpdate=!1)}function r(_,m){_.opacity.value=m.opacity,m.color&&_.diffuse.value.copy(m.color),m.emissive&&_.emissive.value.copy(m.emissive).multiplyScalar(m.emissiveIntensity),m.map&&(_.map.value=m.map,n(m.map,_.mapTransform)),m.alphaMap&&(_.alphaMap.value=m.alphaMap,n(m.alphaMap,_.alphaMapTransform)),m.bumpMap&&(_.bumpMap.value=m.bumpMap,n(m.bumpMap,_.bumpMapTransform),_.bumpScale.value=m.bumpScale,m.side===xn&&(_.bumpScale.value*=-1)),m.normalMap&&(_.normalMap.value=m.normalMap,n(m.normalMap,_.normalMapTransform),_.normalScale.value.copy(m.normalScale),m.side===xn&&_.normalScale.value.negate()),m.displacementMap&&(_.displacementMap.value=m.displacementMap,n(m.displacementMap,_.displacementMapTransform),_.displacementScale.value=m.displacementScale,_.displacementBias.value=m.displacementBias),m.emissiveMap&&(_.emissiveMap.value=m.emissiveMap,n(m.emissiveMap,_.emissiveMapTransform)),m.specularMap&&(_.specularMap.value=m.specularMap,n(m.specularMap,_.specularMapTransform)),m.alphaTest>0&&(_.alphaTest.value=m.alphaTest);const v=e.get(m),w=v.envMap,b=v.envMapRotation;w&&(_.envMap.value=w,_.envMapRotation.value.setFromMatrix4(jT.makeRotationFromEuler(b)).transpose(),w.isCubeTexture&&w.isRenderTargetTexture===!1&&_.envMapRotation.value.premultiply(Ym),_.reflectivity.value=m.reflectivity,_.ior.value=m.ior,_.refractionRatio.value=m.refractionRatio),m.lightMap&&(_.lightMap.value=m.lightMap,_.lightMapIntensity.value=m.lightMapIntensity,n(m.lightMap,_.lightMapTransform)),m.aoMap&&(_.aoMap.value=m.aoMap,_.aoMapIntensity.value=m.aoMapIntensity,n(m.aoMap,_.aoMapTransform))}function o(_,m){_.diffuse.value.copy(m.color),_.opacity.value=m.opacity,m.map&&(_.map.value=m.map,n(m.map,_.mapTransform))}function a(_,m){_.dashSize.value=m.dashSize,_.totalSize.value=m.dashSize+m.gapSize,_.scale.value=m.scale}function l(_,m,v,w){_.diffuse.value.copy(m.color),_.opacity.value=m.opacity,_.size.value=m.size*v,_.scale.value=w*.5,m.map&&(_.map.value=m.map,n(m.map,_.uvTransform)),m.alphaMap&&(_.alphaMap.value=m.alphaMap,n(m.alphaMap,_.alphaMapTransform)),m.alphaTest>0&&(_.alphaTest.value=m.alphaTest)}function c(_,m){_.diffuse.value.copy(m.color),_.opacity.value=m.opacity,_.rotation.value=m.rotation,m.map&&(_.map.value=m.map,n(m.map,_.mapTransform)),m.alphaMap&&(_.alphaMap.value=m.alphaMap,n(m.alphaMap,_.alphaMapTransform)),m.alphaTest>0&&(_.alphaTest.value=m.alphaTest)}function u(_,m){_.specular.value.copy(m.specular),_.shininess.value=Math.max(m.shininess,1e-4)}function f(_,m){m.gradientMap&&(_.gradientMap.value=m.gradientMap)}function d(_,m){_.metalness.value=m.metalness,m.metalnessMap&&(_.metalnessMap.value=m.metalnessMap,n(m.metalnessMap,_.metalnessMapTransform)),_.roughness.value=m.roughness,m.roughnessMap&&(_.roughnessMap.value=m.roughnessMap,n(m.roughnessMap,_.roughnessMapTransform)),m.envMap&&(_.envMapIntensity.value=m.envMapIntensity)}function p(_,m,v){_.ior.value=m.ior,m.sheen>0&&(_.sheenColor.value.copy(m.sheenColor).multiplyScalar(m.sheen),_.sheenRoughness.value=m.sheenRoughness,m.sheenColorMap&&(_.sheenColorMap.value=m.sheenColorMap,n(m.sheenColorMap,_.sheenColorMapTransform)),m.sheenRoughnessMap&&(_.sheenRoughnessMap.value=m.sheenRoughnessMap,n(m.sheenRoughnessMap,_.sheenRoughnessMapTransform))),m.clearcoat>0&&(_.clearcoat.value=m.clearcoat,_.clearcoatRoughness.value=m.clearcoatRoughness,m.clearcoatMap&&(_.clearcoatMap.value=m.clearcoatMap,n(m.clearcoatMap,_.clearcoatMapTransform)),m.clearcoatRoughnessMap&&(_.clearcoatRoughnessMap.value=m.clearcoatRoughnessMap,n(m.clearcoatRoughnessMap,_.clearcoatRoughnessMapTransform)),m.clearcoatNormalMap&&(_.clearcoatNormalMap.value=m.clearcoatNormalMap,n(m.clearcoatNormalMap,_.clearcoatNormalMapTransform),_.clearcoatNormalScale.value.copy(m.clearcoatNormalScale),m.side===xn&&_.clearcoatNormalScale.value.negate())),m.dispersion>0&&(_.dispersion.value=m.dispersion),m.iridescence>0&&(_.iridescence.value=m.iridescence,_.iridescenceIOR.value=m.iridescenceIOR,_.iridescenceThicknessMinimum.value=m.iridescenceThicknessRange[0],_.iridescenceThicknessMaximum.value=m.iridescenceThicknessRange[1],m.iridescenceMap&&(_.iridescenceMap.value=m.iridescenceMap,n(m.iridescenceMap,_.iridescenceMapTransform)),m.iridescenceThicknessMap&&(_.iridescenceThicknessMap.value=m.iridescenceThicknessMap,n(m.iridescenceThicknessMap,_.iridescenceThicknessMapTransform))),m.transmission>0&&(_.transmission.value=m.transmission,_.transmissionSamplerMap.value=v.texture,_.transmissionSamplerSize.value.set(v.width,v.height),m.transmissionMap&&(_.transmissionMap.value=m.transmissionMap,n(m.transmissionMap,_.transmissionMapTransform)),_.thickness.value=m.thickness,m.thicknessMap&&(_.thicknessMap.value=m.thicknessMap,n(m.thicknessMap,_.thicknessMapTransform)),_.attenuationDistance.value=m.attenuationDistance,_.attenuationColor.value.copy(m.attenuationColor)),m.anisotropy>0&&(_.anisotropyVector.value.set(m.anisotropy*Math.cos(m.anisotropyRotation),m.anisotropy*Math.sin(m.anisotropyRotation)),m.anisotropyMap&&(_.anisotropyMap.value=m.anisotropyMap,n(m.anisotropyMap,_.anisotropyMapTransform))),_.specularIntensity.value=m.specularIntensity,_.specularColor.value.copy(m.specularColor),m.specularColorMap&&(_.specularColorMap.value=m.specularColorMap,n(m.specularColorMap,_.specularColorMapTransform)),m.specularIntensityMap&&(_.specularIntensityMap.value=m.specularIntensityMap,n(m.specularIntensityMap,_.specularIntensityMapTransform))}function g(_,m){m.matcap&&(_.matcap.value=m.matcap)}function M(_,m){const v=e.get(m).light;_.referencePosition.value.setFromMatrixPosition(v.matrixWorld),_.nearDistance.value=v.shadow.camera.near,_.farDistance.value=v.shadow.camera.far}return{refreshFogUniforms:i,refreshMaterialUniforms:s}}function ZT(t,e,n,i){let s={},r={},o=[];const a=t.getParameter(t.MAX_UNIFORM_BUFFER_BINDINGS);function l(v,w){const b=w.program;i.uniformBlockBinding(v,b)}function c(v,w){let b=s[v.id];b===void 0&&(g(v),b=u(v),s[v.id]=b,v.addEventListener("dispose",_));const L=w.program;i.updateUBOMapping(v,L);const C=e.render.frame;r[v.id]!==C&&(d(v),r[v.id]=C)}function u(v){const w=f();v.__bindingPointIndex=w;const b=t.createBuffer(),L=v.__size,C=v.usage;return t.bindBuffer(t.UNIFORM_BUFFER,b),t.bufferData(t.UNIFORM_BUFFER,L,C),t.bindBuffer(t.UNIFORM_BUFFER,null),t.bindBufferBase(t.UNIFORM_BUFFER,w,b),b}function f(){for(let v=0;v<a;v++)if(o.indexOf(v)===-1)return o.push(v),v;return gt("WebGLRenderer: Maximum number of simultaneously usable uniforms groups reached."),0}function d(v){const w=s[v.id],b=v.uniforms,L=v.__cache;t.bindBuffer(t.UNIFORM_BUFFER,w);for(let C=0,T=b.length;C<T;C++){const x=Array.isArray(b[C])?b[C]:[b[C]];for(let E=0,V=x.length;E<V;E++){const D=x[E];if(p(D,C,E,L)===!0){const F=D.__offset,Z=Array.isArray(D.value)?D.value:[D.value];let ee=0;for(let G=0;G<Z.length;G++){const q=Z[G],k=M(q);typeof q=="number"||typeof q=="boolean"?(D.__data[0]=q,t.bufferSubData(t.UNIFORM_BUFFER,F+ee,D.__data)):q.isMatrix3?(D.__data[0]=q.elements[0],D.__data[1]=q.elements[1],D.__data[2]=q.elements[2],D.__data[3]=0,D.__data[4]=q.elements[3],D.__data[5]=q.elements[4],D.__data[6]=q.elements[5],D.__data[7]=0,D.__data[8]=q.elements[6],D.__data[9]=q.elements[7],D.__data[10]=q.elements[8],D.__data[11]=0):ArrayBuffer.isView(q)?D.__data.set(new q.constructor(q.buffer,q.byteOffset,D.__data.length)):(q.toArray(D.__data,ee),ee+=k.storage/Float32Array.BYTES_PER_ELEMENT)}t.bufferSubData(t.UNIFORM_BUFFER,F,D.__data)}}}t.bindBuffer(t.UNIFORM_BUFFER,null)}function p(v,w,b,L){const C=v.value,T=w+"_"+b;if(L[T]===void 0)return typeof C=="number"||typeof C=="boolean"?L[T]=C:ArrayBuffer.isView(C)?L[T]=C.slice():L[T]=C.clone(),!0;{const x=L[T];if(typeof C=="number"||typeof C=="boolean"){if(x!==C)return L[T]=C,!0}else{if(ArrayBuffer.isView(C))return!0;if(x.equals(C)===!1)return x.copy(C),!0}}return!1}function g(v){const w=v.uniforms;let b=0;const L=16;for(let T=0,x=w.length;T<x;T++){const E=Array.isArray(w[T])?w[T]:[w[T]];for(let V=0,D=E.length;V<D;V++){const F=E[V],Z=Array.isArray(F.value)?F.value:[F.value];for(let ee=0,G=Z.length;ee<G;ee++){const q=Z[ee],k=M(q),I=b%L,R=I%k.boundary,re=I+R;b+=R,re!==0&&L-re<k.storage&&(b+=L-re),F.__data=new Float32Array(k.storage/Float32Array.BYTES_PER_ELEMENT),F.__offset=b,b+=k.storage}}}const C=b%L;return C>0&&(b+=L-C),v.__size=b,v.__cache={},this}function M(v){const w={boundary:0,storage:0};return typeof v=="number"||typeof v=="boolean"?(w.boundary=4,w.storage=4):v.isVector2?(w.boundary=8,w.storage=8):v.isVector3||v.isColor?(w.boundary=16,w.storage=12):v.isVector4?(w.boundary=16,w.storage=16):v.isMatrix3?(w.boundary=48,w.storage=48):v.isMatrix4?(w.boundary=64,w.storage=64):v.isTexture?tt("WebGLRenderer: Texture samplers can not be part of an uniforms group."):ArrayBuffer.isView(v)?(w.boundary=16,w.storage=v.byteLength):tt("WebGLRenderer: Unsupported uniform value type.",v),w}function _(v){const w=v.target;w.removeEventListener("dispose",_);const b=o.indexOf(w.__bindingPointIndex);o.splice(b,1),t.deleteBuffer(s[w.id]),delete s[w.id],delete r[w.id]}function m(){for(const v in s)t.deleteBuffer(s[v]);o=[],s={},r={}}return{bind:l,update:c,dispose:m}}const JT=new Uint16Array([12469,15057,12620,14925,13266,14620,13807,14376,14323,13990,14545,13625,14713,13328,14840,12882,14931,12528,14996,12233,15039,11829,15066,11525,15080,11295,15085,10976,15082,10705,15073,10495,13880,14564,13898,14542,13977,14430,14158,14124,14393,13732,14556,13410,14702,12996,14814,12596,14891,12291,14937,11834,14957,11489,14958,11194,14943,10803,14921,10506,14893,10278,14858,9960,14484,14039,14487,14025,14499,13941,14524,13740,14574,13468,14654,13106,14743,12678,14818,12344,14867,11893,14889,11509,14893,11180,14881,10751,14852,10428,14812,10128,14765,9754,14712,9466,14764,13480,14764,13475,14766,13440,14766,13347,14769,13070,14786,12713,14816,12387,14844,11957,14860,11549,14868,11215,14855,10751,14825,10403,14782,10044,14729,9651,14666,9352,14599,9029,14967,12835,14966,12831,14963,12804,14954,12723,14936,12564,14917,12347,14900,11958,14886,11569,14878,11247,14859,10765,14828,10401,14784,10011,14727,9600,14660,9289,14586,8893,14508,8533,15111,12234,15110,12234,15104,12216,15092,12156,15067,12010,15028,11776,14981,11500,14942,11205,14902,10752,14861,10393,14812,9991,14752,9570,14682,9252,14603,8808,14519,8445,14431,8145,15209,11449,15208,11451,15202,11451,15190,11438,15163,11384,15117,11274,15055,10979,14994,10648,14932,10343,14871,9936,14803,9532,14729,9218,14645,8742,14556,8381,14461,8020,14365,7603,15273,10603,15272,10607,15267,10619,15256,10631,15231,10614,15182,10535,15118,10389,15042,10167,14963,9787,14883,9447,14800,9115,14710,8665,14615,8318,14514,7911,14411,7507,14279,7198,15314,9675,15313,9683,15309,9712,15298,9759,15277,9797,15229,9773,15166,9668,15084,9487,14995,9274,14898,8910,14800,8539,14697,8234,14590,7790,14479,7409,14367,7067,14178,6621,15337,8619,15337,8631,15333,8677,15325,8769,15305,8871,15264,8940,15202,8909,15119,8775,15022,8565,14916,8328,14804,8009,14688,7614,14569,7287,14448,6888,14321,6483,14088,6171,15350,7402,15350,7419,15347,7480,15340,7613,15322,7804,15287,7973,15229,8057,15148,8012,15046,7846,14933,7611,14810,7357,14682,7069,14552,6656,14421,6316,14251,5948,14007,5528,15356,5942,15356,5977,15353,6119,15348,6294,15332,6551,15302,6824,15249,7044,15171,7122,15070,7050,14949,6861,14818,6611,14679,6349,14538,6067,14398,5651,14189,5311,13935,4958,15359,4123,15359,4153,15356,4296,15353,4646,15338,5160,15311,5508,15263,5829,15188,6042,15088,6094,14966,6001,14826,5796,14678,5543,14527,5287,14377,4985,14133,4586,13869,4257,15360,1563,15360,1642,15358,2076,15354,2636,15341,3350,15317,4019,15273,4429,15203,4732,15105,4911,14981,4932,14836,4818,14679,4621,14517,4386,14359,4156,14083,3795,13808,3437,15360,122,15360,137,15358,285,15355,636,15344,1274,15322,2177,15281,2765,15215,3223,15120,3451,14995,3569,14846,3567,14681,3466,14511,3305,14344,3121,14037,2800,13753,2467,15360,0,15360,1,15359,21,15355,89,15346,253,15325,479,15287,796,15225,1148,15133,1492,15008,1749,14856,1882,14685,1886,14506,1783,14324,1608,13996,1398,13702,1183]);let Zn=null;function QT(){return Zn===null&&(Zn=new VM(JT,16,16,Ds,Fi),Zn.name="DFG_LUT",Zn.minFilter=ln,Zn.magFilter=ln,Zn.wrapS=wi,Zn.wrapT=wi,Zn.generateMipmaps=!1,Zn.needsUpdate=!0),Zn}class eA{constructor(e={}){const{canvas:n=tM(),context:i=null,depth:s=!0,stencil:r=!1,alpha:o=!1,antialias:a=!1,premultipliedAlpha:l=!0,preserveDrawingBuffer:c=!1,powerPreference:u="default",failIfMajorPerformanceCaveat:f=!1,reversedDepthBuffer:d=!1,outputBufferType:p=Tn}=e;this.isWebGLRenderer=!0;let g;if(i!==null){if(typeof WebGLRenderingContext<"u"&&i instanceof WebGLRenderingContext)throw new Error("THREE.WebGLRenderer: WebGL 1 is not supported since r163.");g=i.getContextAttributes().alpha}else g=o;const M=p,_=new Set([Vu,ku,Bu]),m=new Set([Tn,di,po,mo,Fu,Ou]),v=new Uint32Array(4),w=new Int32Array(4),b=new te;let L=null,C=null;const T=[],x=[];let E=null;this.domElement=n,this.debug={checkShaderErrors:!0,onShaderError:null},this.autoClear=!0,this.autoClearColor=!0,this.autoClearDepth=!0,this.autoClearStencil=!0,this.sortObjects=!0,this.clippingPlanes=[],this.localClippingEnabled=!1,this.toneMapping=li,this.toneMappingExposure=1,this.transmissionResolutionScale=1;const V=this;let D=!1,F=null;this._outputColorSpace=Ln;let Z=0,ee=0,G=null,q=-1,k=null;const I=new Bt,R=new Bt;let re=null;const Me=new _t(0);let he=0,He=n.width,rt=n.height,Ke=1,H=null,N=null;const z=new Bt(0,0,He,rt),Q=new Bt(0,0,He,rt);let xe=!1;const be=new Xu;let Je=!1,P=!1;const O=new $t,J=new te,ue=new Bt,fe={background:null,fog:null,environment:null,overrideMaterial:null,isScene:!0};let me=!1;function Ae(){return G===null?Ke:1}let U=i;function j(y,Y){return n.getContext(y,Y)}try{const y={alpha:!0,depth:s,stencil:r,antialias:a,premultipliedAlpha:l,preserveDrawingBuffer:c,powerPreference:u,failIfMajorPerformanceCaveat:f};if("setAttribute"in n&&n.setAttribute("data-engine",`three.js r${Du}`),n.addEventListener("webglcontextlost",ye,!1),n.addEventListener("webglcontextrestored",qe,!1),n.addEventListener("webglcontextcreationerror",at,!1),U===null){const Y="webgl2";if(U=j(Y,y),U===null)throw j(Y)?new Error("Error creating WebGL context with your selected attributes."):new Error("Error creating WebGL context.")}}catch(y){throw gt("WebGLRenderer: "+y.message),y}let ie,Ce,oe,De,A,S,$,ce,ge,Se,Ee,de,_e,Ne,Le,Te,we,nt,ct,vt,W,Re,ve;function Be(){ie=new Q1(U),ie.init(),W=new WT(U,ie),Ce=new $1(U,ie,e,W),oe=new GT(U,ie),Ce.reversedDepthBuffer&&d&&oe.buffers.depth.setReversed(!0),De=new nE(U),A=new CT,S=new HT(U,ie,oe,A,Ce,W,De),$=new J1(V),ce=new oy(U),Re=new H1(U,ce),ge=new eE(U,ce,De,Re),Se=new sE(U,ge,ce,Re,De),nt=new iE(U,Ce,S),Le=new X1(A),Ee=new wT(V,$,ie,Ce,Re,Le),de=new KT(V,A),_e=new PT,Ne=new FT(ie),we=new G1(V,$,oe,Se,g,l),Te=new zT(V,Se,Ce),ve=new ZT(U,De,Ce,oe),ct=new W1(U,ie,De),vt=new tE(U,ie,De),De.programs=Ee.programs,V.capabilities=Ce,V.extensions=ie,V.properties=A,V.renderLists=_e,V.shadowMap=Te,V.state=oe,V.info=De}Be(),M!==Tn&&(E=new oE(M,n.width,n.height,s,r));const Pe=new YT(V,U);this.xr=Pe,this.getContext=function(){return U},this.getContextAttributes=function(){return U.getContextAttributes()},this.forceContextLoss=function(){const y=ie.get("WEBGL_lose_context");y&&y.loseContext()},this.forceContextRestore=function(){const y=ie.get("WEBGL_lose_context");y&&y.restoreContext()},this.getPixelRatio=function(){return Ke},this.setPixelRatio=function(y){y!==void 0&&(Ke=y,this.setSize(He,rt,!1))},this.getSize=function(y){return y.set(He,rt)},this.setSize=function(y,Y,ae=!0){if(Pe.isPresenting){tt("WebGLRenderer: Can't change size while VR device is presenting.");return}He=y,rt=Y,n.width=Math.floor(y*Ke),n.height=Math.floor(Y*Ke),ae===!0&&(n.style.width=y+"px",n.style.height=Y+"px"),E!==null&&E.setSize(n.width,n.height),this.setViewport(0,0,y,Y)},this.getDrawingBufferSize=function(y){return y.set(He*Ke,rt*Ke).floor()},this.setDrawingBufferSize=function(y,Y,ae){He=y,rt=Y,Ke=ae,n.width=Math.floor(y*ae),n.height=Math.floor(Y*ae),this.setViewport(0,0,y,Y)},this.setEffects=function(y){if(M===Tn){gt("THREE.WebGLRenderer: setEffects() requires outputBufferType set to HalfFloatType or FloatType.");return}if(y){for(let Y=0;Y<y.length;Y++)if(y[Y].isOutputPass===!0){tt("THREE.WebGLRenderer: OutputPass is not needed in setEffects(). Tone mapping and color space conversion are applied automatically.");break}}E.setEffects(y||[])},this.getCurrentViewport=function(y){return y.copy(I)},this.getViewport=function(y){return y.copy(z)},this.setViewport=function(y,Y,ae,ne){y.isVector4?z.set(y.x,y.y,y.z,y.w):z.set(y,Y,ae,ne),oe.viewport(I.copy(z).multiplyScalar(Ke).round())},this.getScissor=function(y){return y.copy(Q)},this.setScissor=function(y,Y,ae,ne){y.isVector4?Q.set(y.x,y.y,y.z,y.w):Q.set(y,Y,ae,ne),oe.scissor(R.copy(Q).multiplyScalar(Ke).round())},this.getScissorTest=function(){return xe},this.setScissorTest=function(y){oe.setScissorTest(xe=y)},this.setOpaqueSort=function(y){H=y},this.setTransparentSort=function(y){N=y},this.getClearColor=function(y){return y.copy(we.getClearColor())},this.setClearColor=function(){we.setClearColor(...arguments)},this.getClearAlpha=function(){return we.getClearAlpha()},this.setClearAlpha=function(){we.setClearAlpha(...arguments)},this.clear=function(y=!0,Y=!0,ae=!0){let ne=0;if(y){let se=!1;if(G!==null){const Oe=G.texture.format;se=_.has(Oe)}if(se){const Oe=G.texture.type,ze=m.has(Oe),Fe=we.getClearColor(),We=we.getClearAlpha(),je=Fe.r,lt=Fe.g,dt=Fe.b;ze?(v[0]=je,v[1]=lt,v[2]=dt,v[3]=We,U.clearBufferuiv(U.COLOR,0,v)):(w[0]=je,w[1]=lt,w[2]=dt,w[3]=We,U.clearBufferiv(U.COLOR,0,w))}else ne|=U.COLOR_BUFFER_BIT}Y&&(ne|=U.DEPTH_BUFFER_BIT,this.state.buffers.depth.setMask(!0)),ae&&(ne|=U.STENCIL_BUFFER_BIT,this.state.buffers.stencil.setMask(4294967295)),ne!==0&&U.clear(ne)},this.clearColor=function(){this.clear(!0,!1,!1)},this.clearDepth=function(){this.clear(!1,!0,!1)},this.clearStencil=function(){this.clear(!1,!1,!0)},this.setNodesHandler=function(y){y.setRenderer(this),F=y},this.dispose=function(){n.removeEventListener("webglcontextlost",ye,!1),n.removeEventListener("webglcontextrestored",qe,!1),n.removeEventListener("webglcontextcreationerror",at,!1),we.dispose(),_e.dispose(),Ne.dispose(),A.dispose(),$.dispose(),Se.dispose(),Re.dispose(),ve.dispose(),Ee.dispose(),Pe.dispose(),Pe.removeEventListener("sessionstart",ed),Pe.removeEventListener("sessionend",td),ds.stop()};function ye(y){y.preventDefault(),Cf("WebGLRenderer: Context Lost."),D=!0}function qe(){Cf("WebGLRenderer: Context Restored."),D=!1;const y=De.autoReset,Y=Te.enabled,ae=Te.autoUpdate,ne=Te.needsUpdate,se=Te.type;Be(),De.autoReset=y,Te.enabled=Y,Te.autoUpdate=ae,Te.needsUpdate=ne,Te.type=se}function at(y){gt("WebGLRenderer: A WebGL context could not be created. Reason: ",y.statusMessage)}function zt(y){const Y=y.target;Y.removeEventListener("dispose",zt),wt(Y)}function wt(y){hi(y),A.remove(y)}function hi(y){const Y=A.get(y).programs;Y!==void 0&&(Y.forEach(function(ae){Ee.releaseProgram(ae)}),y.isShaderMaterial&&Ee.releaseShaderCache(y))}this.renderBufferDirect=function(y,Y,ae,ne,se,Oe){Y===null&&(Y=fe);const ze=se.isMesh&&se.matrixWorld.determinant()<0,Fe=Qm(y,Y,ae,ne,se);oe.setMaterial(ne,ze);let We=ae.index,je=1;if(ne.wireframe===!0){if(We=ge.getWireframeAttribute(ae),We===void 0)return;je=2}const lt=ae.drawRange,dt=ae.attributes.position;let Ze=lt.start*je,Ct=(lt.start+lt.count)*je;Oe!==null&&(Ze=Math.max(Ze,Oe.start*je),Ct=Math.min(Ct,(Oe.start+Oe.count)*je)),We!==null?(Ze=Math.max(Ze,0),Ct=Math.min(Ct,We.count)):dt!=null&&(Ze=Math.max(Ze,0),Ct=Math.min(Ct,dt.count));const Gt=Ct-Ze;if(Gt<0||Gt===1/0)return;Re.setup(se,ne,Fe,ae,We);let Ft,Rt=ct;if(We!==null&&(Ft=ce.get(We),Rt=vt,Rt.setIndex(Ft)),se.isMesh)ne.wireframe===!0?(oe.setLineWidth(ne.wireframeLinewidth*Ae()),Rt.setMode(U.LINES)):Rt.setMode(U.TRIANGLES);else if(se.isLine){let tn=ne.linewidth;tn===void 0&&(tn=1),oe.setLineWidth(tn*Ae()),se.isLineSegments?Rt.setMode(U.LINES):se.isLineLoop?Rt.setMode(U.LINE_LOOP):Rt.setMode(U.LINE_STRIP)}else se.isPoints?Rt.setMode(U.POINTS):se.isSprite&&Rt.setMode(U.TRIANGLES);if(se.isBatchedMesh)if(ie.get("WEBGL_multi_draw"))Rt.renderMultiDraw(se._multiDrawStarts,se._multiDrawCounts,se._multiDrawCount);else{const tn=se._multiDrawStarts,ke=se._multiDrawCounts,yn=se._multiDrawCount,mt=We?ce.get(We).bytesPerElement:1,Rn=A.get(ne).currentProgram.getUniforms();for(let qn=0;qn<yn;qn++)Rn.setValue(U,"_gl_DrawID",qn),Rt.render(tn[qn]/mt,ke[qn])}else if(se.isInstancedMesh)Rt.renderInstances(Ze,Gt,se.count);else if(ae.isInstancedBufferGeometry){const tn=ae._maxInstanceCount!==void 0?ae._maxInstanceCount:1/0,ke=Math.min(ae.instanceCount,tn);Rt.renderInstances(Ze,Gt,ke)}else Rt.render(Ze,Gt)};function Xn(y,Y,ae){y.transparent===!0&&y.side===Ti&&y.forceSinglePass===!1?(y.side=xn,y.needsUpdate=!0,Ao(y,Y,ae),y.side=as,y.needsUpdate=!0,Ao(y,Y,ae),y.side=Ti):Ao(y,Y,ae)}this.compile=function(y,Y,ae=null){ae===null&&(ae=y),C=Ne.get(ae),C.init(Y),x.push(C),ae.traverseVisible(function(se){se.isLight&&se.layers.test(Y.layers)&&(C.pushLight(se),se.castShadow&&C.pushShadow(se))}),y!==ae&&y.traverseVisible(function(se){se.isLight&&se.layers.test(Y.layers)&&(C.pushLight(se),se.castShadow&&C.pushShadow(se))}),C.setupLights();const ne=new Set;return y.traverse(function(se){if(!(se.isMesh||se.isPoints||se.isLine||se.isSprite))return;const Oe=se.material;if(Oe)if(Array.isArray(Oe))for(let ze=0;ze<Oe.length;ze++){const Fe=Oe[ze];Xn(Fe,ae,se),ne.add(Fe)}else Xn(Oe,ae,se),ne.add(Oe)}),C=x.pop(),ne},this.compileAsync=function(y,Y,ae=null){const ne=this.compile(y,Y,ae);return new Promise(se=>{function Oe(){if(ne.forEach(function(ze){A.get(ze).currentProgram.isReady()&&ne.delete(ze)}),ne.size===0){se(y);return}setTimeout(Oe,10)}ie.get("KHR_parallel_shader_compile")!==null?Oe():setTimeout(Oe,10)})};let Za=null;function Zm(y){Za&&Za(y)}function ed(){ds.stop()}function td(){ds.start()}const ds=new zm;ds.setAnimationLoop(Zm),typeof self<"u"&&ds.setContext(self),this.setAnimationLoop=function(y){Za=y,Pe.setAnimationLoop(y),y===null?ds.stop():ds.start()},Pe.addEventListener("sessionstart",ed),Pe.addEventListener("sessionend",td),this.render=function(y,Y){if(Y!==void 0&&Y.isCamera!==!0){gt("WebGLRenderer.render: camera is not an instance of THREE.Camera.");return}if(D===!0)return;F!==null&&F.renderStart(y,Y);const ae=Pe.enabled===!0&&Pe.isPresenting===!0,ne=E!==null&&(G===null||ae)&&E.begin(V,G);if(y.matrixWorldAutoUpdate===!0&&y.updateMatrixWorld(),Y.parent===null&&Y.matrixWorldAutoUpdate===!0&&Y.updateMatrixWorld(),Pe.enabled===!0&&Pe.isPresenting===!0&&(E===null||E.isCompositing()===!1)&&(Pe.cameraAutoUpdate===!0&&Pe.updateCamera(Y),Y=Pe.getCamera()),y.isScene===!0&&y.onBeforeRender(V,y,Y,G),C=Ne.get(y,x.length),C.init(Y),C.state.textureUnits=S.getTextureUnits(),x.push(C),O.multiplyMatrices(Y.projectionMatrix,Y.matrixWorldInverse),be.setFromProjectionMatrix(O,oi,Y.reversedDepth),P=this.localClippingEnabled,Je=Le.init(this.clippingPlanes,P),L=_e.get(y,T.length),L.init(),T.push(L),Pe.enabled===!0&&Pe.isPresenting===!0){const ze=V.xr.getDepthSensingMesh();ze!==null&&Ja(ze,Y,-1/0,V.sortObjects)}Ja(y,Y,0,V.sortObjects),L.finish(),V.sortObjects===!0&&L.sort(H,N),me=Pe.enabled===!1||Pe.isPresenting===!1||Pe.hasDepthSensing()===!1,me&&we.addToRenderList(L,y),this.info.render.frame++,Je===!0&&Le.beginShadows();const se=C.state.shadowsArray;if(Te.render(se,y,Y),Je===!0&&Le.endShadows(),this.info.autoReset===!0&&this.info.reset(),(ne&&E.hasRenderPass())===!1){const ze=L.opaque,Fe=L.transmissive;if(C.setupLights(),Y.isArrayCamera){const We=Y.cameras;if(Fe.length>0)for(let je=0,lt=We.length;je<lt;je++){const dt=We[je];id(ze,Fe,y,dt)}me&&we.render(y);for(let je=0,lt=We.length;je<lt;je++){const dt=We[je];nd(L,y,dt,dt.viewport)}}else Fe.length>0&&id(ze,Fe,y,Y),me&&we.render(y),nd(L,y,Y)}G!==null&&ee===0&&(S.updateMultisampleRenderTarget(G),S.updateRenderTargetMipmap(G)),ne&&E.end(V),y.isScene===!0&&y.onAfterRender(V,y,Y),Re.resetDefaultState(),q=-1,k=null,x.pop(),x.length>0?(C=x[x.length-1],S.setTextureUnits(C.state.textureUnits),Je===!0&&Le.setGlobalState(V.clippingPlanes,C.state.camera)):C=null,T.pop(),T.length>0?L=T[T.length-1]:L=null,F!==null&&F.renderEnd()};function Ja(y,Y,ae,ne){if(y.visible===!1)return;if(y.layers.test(Y.layers)){if(y.isGroup)ae=y.renderOrder;else if(y.isLOD)y.autoUpdate===!0&&y.update(Y);else if(y.isLightProbeGrid)C.pushLightProbeGrid(y);else if(y.isLight)C.pushLight(y),y.castShadow&&C.pushShadow(y);else if(y.isSprite){if(!y.frustumCulled||be.intersectsSprite(y)){ne&&ue.setFromMatrixPosition(y.matrixWorld).applyMatrix4(O);const ze=Se.update(y),Fe=y.material;Fe.visible&&L.push(y,ze,Fe,ae,ue.z,null)}}else if((y.isMesh||y.isLine||y.isPoints)&&(!y.frustumCulled||be.intersectsObject(y))){const ze=Se.update(y),Fe=y.material;if(ne&&(y.boundingSphere!==void 0?(y.boundingSphere===null&&y.computeBoundingSphere(),ue.copy(y.boundingSphere.center)):(ze.boundingSphere===null&&ze.computeBoundingSphere(),ue.copy(ze.boundingSphere.center)),ue.applyMatrix4(y.matrixWorld).applyMatrix4(O)),Array.isArray(Fe)){const We=ze.groups;for(let je=0,lt=We.length;je<lt;je++){const dt=We[je],Ze=Fe[dt.materialIndex];Ze&&Ze.visible&&L.push(y,ze,Ze,ae,ue.z,dt)}}else Fe.visible&&L.push(y,ze,Fe,ae,ue.z,null)}}const Oe=y.children;for(let ze=0,Fe=Oe.length;ze<Fe;ze++)Ja(Oe[ze],Y,ae,ne)}function nd(y,Y,ae,ne){const{opaque:se,transmissive:Oe,transparent:ze}=y;C.setupLightsView(ae),Je===!0&&Le.setGlobalState(V.clippingPlanes,ae),ne&&oe.viewport(I.copy(ne)),se.length>0&&To(se,Y,ae),Oe.length>0&&To(Oe,Y,ae),ze.length>0&&To(ze,Y,ae),oe.buffers.depth.setTest(!0),oe.buffers.depth.setMask(!0),oe.buffers.color.setMask(!0),oe.setPolygonOffset(!1)}function id(y,Y,ae,ne){if((ae.isScene===!0?ae.overrideMaterial:null)!==null)return;if(C.state.transmissionRenderTarget[ne.id]===void 0){const Ze=ie.has("EXT_color_buffer_half_float")||ie.has("EXT_color_buffer_float");C.state.transmissionRenderTarget[ne.id]=new ci(1,1,{generateMipmaps:!0,type:Ze?Fi:Tn,minFilter:As,samples:Math.max(4,Ce.samples),stencilBuffer:r,resolveDepthBuffer:!1,resolveStencilBuffer:!1,colorSpace:ht.workingColorSpace})}const Oe=C.state.transmissionRenderTarget[ne.id],ze=ne.viewport||I;Oe.setSize(ze.z*V.transmissionResolutionScale,ze.w*V.transmissionResolutionScale);const Fe=V.getRenderTarget(),We=V.getActiveCubeFace(),je=V.getActiveMipmapLevel();V.setRenderTarget(Oe),V.getClearColor(Me),he=V.getClearAlpha(),he<1&&V.setClearColor(16777215,.5),V.clear(),me&&we.render(ae);const lt=V.toneMapping;V.toneMapping=li;const dt=ne.viewport;if(ne.viewport!==void 0&&(ne.viewport=void 0),C.setupLightsView(ne),Je===!0&&Le.setGlobalState(V.clippingPlanes,ne),To(y,ae,ne),S.updateMultisampleRenderTarget(Oe),S.updateRenderTargetMipmap(Oe),ie.has("WEBGL_multisampled_render_to_texture")===!1){let Ze=!1;for(let Ct=0,Gt=Y.length;Ct<Gt;Ct++){const Ft=Y[Ct],{object:Rt,geometry:tn,material:ke,group:yn}=Ft;if(ke.side===Ti&&Rt.layers.test(ne.layers)){const mt=ke.side;ke.side=xn,ke.needsUpdate=!0,sd(Rt,ae,ne,tn,ke,yn),ke.side=mt,ke.needsUpdate=!0,Ze=!0}}Ze===!0&&(S.updateMultisampleRenderTarget(Oe),S.updateRenderTargetMipmap(Oe))}V.setRenderTarget(Fe,We,je),V.setClearColor(Me,he),dt!==void 0&&(ne.viewport=dt),V.toneMapping=lt}function To(y,Y,ae){const ne=Y.isScene===!0?Y.overrideMaterial:null;for(let se=0,Oe=y.length;se<Oe;se++){const ze=y[se],{object:Fe,geometry:We,group:je}=ze;let lt=ze.material;lt.allowOverride===!0&&ne!==null&&(lt=ne),Fe.layers.test(ae.layers)&&sd(Fe,Y,ae,We,lt,je)}}function sd(y,Y,ae,ne,se,Oe){y.onBeforeRender(V,Y,ae,ne,se,Oe),y.modelViewMatrix.multiplyMatrices(ae.matrixWorldInverse,y.matrixWorld),y.normalMatrix.getNormalMatrix(y.modelViewMatrix),se.onBeforeRender(V,Y,ae,ne,y,Oe),se.transparent===!0&&se.side===Ti&&se.forceSinglePass===!1?(se.side=xn,se.needsUpdate=!0,V.renderBufferDirect(ae,Y,ne,se,y,Oe),se.side=as,se.needsUpdate=!0,V.renderBufferDirect(ae,Y,ne,se,y,Oe),se.side=Ti):V.renderBufferDirect(ae,Y,ne,se,y,Oe),y.onAfterRender(V,Y,ae,ne,se,Oe)}function Ao(y,Y,ae){Y.isScene!==!0&&(Y=fe);const ne=A.get(y),se=C.state.lights,Oe=C.state.shadowsArray,ze=se.state.version,Fe=Ee.getParameters(y,se.state,Oe,Y,ae,C.state.lightProbeGridArray),We=Ee.getProgramCacheKey(Fe);let je=ne.programs;ne.environment=y.isMeshStandardMaterial||y.isMeshLambertMaterial||y.isMeshPhongMaterial?Y.environment:null,ne.fog=Y.fog;const lt=y.isMeshStandardMaterial||y.isMeshLambertMaterial&&!y.envMap||y.isMeshPhongMaterial&&!y.envMap;ne.envMap=$.get(y.envMap||ne.environment,lt),ne.envMapRotation=ne.environment!==null&&y.envMap===null?Y.environmentRotation:y.envMapRotation,je===void 0&&(y.addEventListener("dispose",zt),je=new Map,ne.programs=je);let dt=je.get(We);if(dt!==void 0){if(ne.currentProgram===dt&&ne.lightsStateVersion===ze)return od(y,Fe),dt}else Fe.uniforms=Ee.getUniforms(y),F!==null&&y.isNodeMaterial&&F.build(y,ae,Fe),y.onBeforeCompile(Fe,V),dt=Ee.acquireProgram(Fe,We),je.set(We,dt),ne.uniforms=Fe.uniforms;const Ze=ne.uniforms;return(!y.isShaderMaterial&&!y.isRawShaderMaterial||y.clipping===!0)&&(Ze.clippingPlanes=Le.uniform),od(y,Fe),ne.needsLights=tg(y),ne.lightsStateVersion=ze,ne.needsLights&&(Ze.ambientLightColor.value=se.state.ambient,Ze.lightProbe.value=se.state.probe,Ze.directionalLights.value=se.state.directional,Ze.directionalLightShadows.value=se.state.directionalShadow,Ze.spotLights.value=se.state.spot,Ze.spotLightShadows.value=se.state.spotShadow,Ze.rectAreaLights.value=se.state.rectArea,Ze.ltc_1.value=se.state.rectAreaLTC1,Ze.ltc_2.value=se.state.rectAreaLTC2,Ze.pointLights.value=se.state.point,Ze.pointLightShadows.value=se.state.pointShadow,Ze.hemisphereLights.value=se.state.hemi,Ze.directionalShadowMatrix.value=se.state.directionalShadowMatrix,Ze.spotLightMatrix.value=se.state.spotLightMatrix,Ze.spotLightMap.value=se.state.spotLightMap,Ze.pointShadowMatrix.value=se.state.pointShadowMatrix),ne.lightProbeGrid=C.state.lightProbeGridArray.length>0,ne.currentProgram=dt,ne.uniformsList=null,dt}function rd(y){if(y.uniformsList===null){const Y=y.currentProgram.getUniforms();y.uniformsList=ca.seqWithValue(Y.seq,y.uniforms)}return y.uniformsList}function od(y,Y){const ae=A.get(y);ae.outputColorSpace=Y.outputColorSpace,ae.batching=Y.batching,ae.batchingColor=Y.batchingColor,ae.instancing=Y.instancing,ae.instancingColor=Y.instancingColor,ae.instancingMorph=Y.instancingMorph,ae.skinning=Y.skinning,ae.morphTargets=Y.morphTargets,ae.morphNormals=Y.morphNormals,ae.morphColors=Y.morphColors,ae.morphTargetsCount=Y.morphTargetsCount,ae.numClippingPlanes=Y.numClippingPlanes,ae.numIntersection=Y.numClipIntersection,ae.vertexAlphas=Y.vertexAlphas,ae.vertexTangents=Y.vertexTangents,ae.toneMapping=Y.toneMapping}function Jm(y,Y){if(y.length===0)return null;if(y.length===1)return y[0].texture!==null?y[0]:null;b.setFromMatrixPosition(Y.matrixWorld);for(let ae=0,ne=y.length;ae<ne;ae++){const se=y[ae];if(se.texture!==null&&se.boundingBox.containsPoint(b))return se}return null}function Qm(y,Y,ae,ne,se){Y.isScene!==!0&&(Y=fe),S.resetTextureUnits();const Oe=Y.fog,ze=ne.isMeshStandardMaterial||ne.isMeshLambertMaterial||ne.isMeshPhongMaterial?Y.environment:null,Fe=G===null?V.outputColorSpace:G.isXRRenderTarget===!0?G.texture.colorSpace:ht.workingColorSpace,We=ne.isMeshStandardMaterial||ne.isMeshLambertMaterial&&!ne.envMap||ne.isMeshPhongMaterial&&!ne.envMap,je=$.get(ne.envMap||ze,We),lt=ne.vertexColors===!0&&!!ae.attributes.color&&ae.attributes.color.itemSize===4,dt=!!ae.attributes.tangent&&(!!ne.normalMap||ne.anisotropy>0),Ze=!!ae.morphAttributes.position,Ct=!!ae.morphAttributes.normal,Gt=!!ae.morphAttributes.color;let Ft=li;ne.toneMapped&&(G===null||G.isXRRenderTarget===!0)&&(Ft=V.toneMapping);const Rt=ae.morphAttributes.position||ae.morphAttributes.normal||ae.morphAttributes.color,tn=Rt!==void 0?Rt.length:0,ke=A.get(ne),yn=C.state.lights;if(Je===!0&&(P===!0||y!==k)){const Lt=y===k&&ne.id===q;Le.setState(ne,y,Lt)}let mt=!1;ne.version===ke.__version?(ke.needsLights&&ke.lightsStateVersion!==yn.state.version||ke.outputColorSpace!==Fe||se.isBatchedMesh&&ke.batching===!1||!se.isBatchedMesh&&ke.batching===!0||se.isBatchedMesh&&ke.batchingColor===!0&&se.colorTexture===null||se.isBatchedMesh&&ke.batchingColor===!1&&se.colorTexture!==null||se.isInstancedMesh&&ke.instancing===!1||!se.isInstancedMesh&&ke.instancing===!0||se.isSkinnedMesh&&ke.skinning===!1||!se.isSkinnedMesh&&ke.skinning===!0||se.isInstancedMesh&&ke.instancingColor===!0&&se.instanceColor===null||se.isInstancedMesh&&ke.instancingColor===!1&&se.instanceColor!==null||se.isInstancedMesh&&ke.instancingMorph===!0&&se.morphTexture===null||se.isInstancedMesh&&ke.instancingMorph===!1&&se.morphTexture!==null||ke.envMap!==je||ne.fog===!0&&ke.fog!==Oe||ke.numClippingPlanes!==void 0&&(ke.numClippingPlanes!==Le.numPlanes||ke.numIntersection!==Le.numIntersection)||ke.vertexAlphas!==lt||ke.vertexTangents!==dt||ke.morphTargets!==Ze||ke.morphNormals!==Ct||ke.morphColors!==Gt||ke.toneMapping!==Ft||ke.morphTargetsCount!==tn||!!ke.lightProbeGrid!=C.state.lightProbeGridArray.length>0)&&(mt=!0):(mt=!0,ke.__version=ne.version);let Rn=ke.currentProgram;mt===!0&&(Rn=Ao(ne,Y,se),F&&ne.isNodeMaterial&&F.onUpdateProgram(ne,Rn,ke));let qn=!1,ki=!1,Fs=!1;const Pt=Rn.getUniforms(),Ht=ke.uniforms;if(oe.useProgram(Rn.program)&&(qn=!0,ki=!0,Fs=!0),ne.id!==q&&(q=ne.id,ki=!0),ke.needsLights){const Lt=Jm(C.state.lightProbeGridArray,se);ke.lightProbeGrid!==Lt&&(ke.lightProbeGrid=Lt,ki=!0)}if(qn||k!==y){oe.buffers.depth.getReversed()&&y.reversedDepth!==!0&&(y._reversedDepth=!0,y.updateProjectionMatrix()),Pt.setValue(U,"projectionMatrix",y.projectionMatrix),Pt.setValue(U,"viewMatrix",y.matrixWorldInverse);const zi=Pt.map.cameraPosition;zi!==void 0&&zi.setValue(U,J.setFromMatrixPosition(y.matrixWorld)),Ce.logarithmicDepthBuffer&&Pt.setValue(U,"logDepthBufFC",2/(Math.log(y.far+1)/Math.LN2)),(ne.isMeshPhongMaterial||ne.isMeshToonMaterial||ne.isMeshLambertMaterial||ne.isMeshBasicMaterial||ne.isMeshStandardMaterial||ne.isShaderMaterial)&&Pt.setValue(U,"isOrthographic",y.isOrthographicCamera===!0),k!==y&&(k=y,ki=!0,Fs=!0)}if(ke.needsLights&&(yn.state.directionalShadowMap.length>0&&Pt.setValue(U,"directionalShadowMap",yn.state.directionalShadowMap,S),yn.state.spotShadowMap.length>0&&Pt.setValue(U,"spotShadowMap",yn.state.spotShadowMap,S),yn.state.pointShadowMap.length>0&&Pt.setValue(U,"pointShadowMap",yn.state.pointShadowMap,S)),se.isSkinnedMesh){Pt.setOptional(U,se,"bindMatrix"),Pt.setOptional(U,se,"bindMatrixInverse");const Lt=se.skeleton;Lt&&(Lt.boneTexture===null&&Lt.computeBoneTexture(),Pt.setValue(U,"boneTexture",Lt.boneTexture,S))}se.isBatchedMesh&&(Pt.setOptional(U,se,"batchingTexture"),Pt.setValue(U,"batchingTexture",se._matricesTexture,S),Pt.setOptional(U,se,"batchingIdTexture"),Pt.setValue(U,"batchingIdTexture",se._indirectTexture,S),Pt.setOptional(U,se,"batchingColorTexture"),se._colorsTexture!==null&&Pt.setValue(U,"batchingColorTexture",se._colorsTexture,S));const Vi=ae.morphAttributes;if((Vi.position!==void 0||Vi.normal!==void 0||Vi.color!==void 0)&&nt.update(se,ae,Rn),(ki||ke.receiveShadow!==se.receiveShadow)&&(ke.receiveShadow=se.receiveShadow,Pt.setValue(U,"receiveShadow",se.receiveShadow)),(ne.isMeshStandardMaterial||ne.isMeshLambertMaterial||ne.isMeshPhongMaterial)&&ne.envMap===null&&Y.environment!==null&&(Ht.envMapIntensity.value=Y.environmentIntensity),Ht.dfgLUT!==void 0&&(Ht.dfgLUT.value=QT()),ki){if(Pt.setValue(U,"toneMappingExposure",V.toneMappingExposure),ke.needsLights&&eg(Ht,Fs),Oe&&ne.fog===!0&&de.refreshFogUniforms(Ht,Oe),de.refreshMaterialUniforms(Ht,ne,Ke,rt,C.state.transmissionRenderTarget[y.id]),ke.needsLights&&ke.lightProbeGrid){const Lt=ke.lightProbeGrid;Ht.probesSH.value=Lt.texture,Ht.probesMin.value.copy(Lt.boundingBox.min),Ht.probesMax.value.copy(Lt.boundingBox.max),Ht.probesResolution.value.copy(Lt.resolution)}ca.upload(U,rd(ke),Ht,S)}if(ne.isShaderMaterial&&ne.uniformsNeedUpdate===!0&&(ca.upload(U,rd(ke),Ht,S),ne.uniformsNeedUpdate=!1),ne.isSpriteMaterial&&Pt.setValue(U,"center",se.center),Pt.setValue(U,"modelViewMatrix",se.modelViewMatrix),Pt.setValue(U,"normalMatrix",se.normalMatrix),Pt.setValue(U,"modelMatrix",se.matrixWorld),ne.uniformsGroups!==void 0){const Lt=ne.uniformsGroups;for(let zi=0,Os=Lt.length;zi<Os;zi++){const ad=Lt[zi];ve.update(ad,Rn),ve.bind(ad,Rn)}}return Rn}function eg(y,Y){y.ambientLightColor.needsUpdate=Y,y.lightProbe.needsUpdate=Y,y.directionalLights.needsUpdate=Y,y.directionalLightShadows.needsUpdate=Y,y.pointLights.needsUpdate=Y,y.pointLightShadows.needsUpdate=Y,y.spotLights.needsUpdate=Y,y.spotLightShadows.needsUpdate=Y,y.rectAreaLights.needsUpdate=Y,y.hemisphereLights.needsUpdate=Y}function tg(y){return y.isMeshLambertMaterial||y.isMeshToonMaterial||y.isMeshPhongMaterial||y.isMeshStandardMaterial||y.isShadowMaterial||y.isShaderMaterial&&y.lights===!0}this.getActiveCubeFace=function(){return Z},this.getActiveMipmapLevel=function(){return ee},this.getRenderTarget=function(){return G},this.setRenderTargetTextures=function(y,Y,ae){const ne=A.get(y);ne.__autoAllocateDepthBuffer=y.resolveDepthBuffer===!1,ne.__autoAllocateDepthBuffer===!1&&(ne.__useRenderToTexture=!1),A.get(y.texture).__webglTexture=Y,A.get(y.depthTexture).__webglTexture=ne.__autoAllocateDepthBuffer?void 0:ae,ne.__hasExternalTextures=!0},this.setRenderTargetFramebuffer=function(y,Y){const ae=A.get(y);ae.__webglFramebuffer=Y,ae.__useDefaultFramebuffer=Y===void 0};const ng=U.createFramebuffer();this.setRenderTarget=function(y,Y=0,ae=0){G=y,Z=Y,ee=ae;let ne=null,se=!1,Oe=!1;if(y){const Fe=A.get(y);if(Fe.__useDefaultFramebuffer!==void 0){oe.bindFramebuffer(U.FRAMEBUFFER,Fe.__webglFramebuffer),I.copy(y.viewport),R.copy(y.scissor),re=y.scissorTest,oe.viewport(I),oe.scissor(R),oe.setScissorTest(re),q=-1;return}else if(Fe.__webglFramebuffer===void 0)S.setupRenderTarget(y);else if(Fe.__hasExternalTextures)S.rebindTextures(y,A.get(y.texture).__webglTexture,A.get(y.depthTexture).__webglTexture);else if(y.depthBuffer){const lt=y.depthTexture;if(Fe.__boundDepthTexture!==lt){if(lt!==null&&A.has(lt)&&(y.width!==lt.image.width||y.height!==lt.image.height))throw new Error("WebGLRenderTarget: Attached DepthTexture is initialized to the incorrect size.");S.setupDepthRenderbuffer(y)}}const We=y.texture;(We.isData3DTexture||We.isDataArrayTexture||We.isCompressedArrayTexture)&&(Oe=!0);const je=A.get(y).__webglFramebuffer;y.isWebGLCubeRenderTarget?(Array.isArray(je[Y])?ne=je[Y][ae]:ne=je[Y],se=!0):y.samples>0&&S.useMultisampledRTT(y)===!1?ne=A.get(y).__webglMultisampledFramebuffer:Array.isArray(je)?ne=je[ae]:ne=je,I.copy(y.viewport),R.copy(y.scissor),re=y.scissorTest}else I.copy(z).multiplyScalar(Ke).floor(),R.copy(Q).multiplyScalar(Ke).floor(),re=xe;if(ae!==0&&(ne=ng),oe.bindFramebuffer(U.FRAMEBUFFER,ne)&&oe.drawBuffers(y,ne),oe.viewport(I),oe.scissor(R),oe.setScissorTest(re),se){const Fe=A.get(y.texture);U.framebufferTexture2D(U.FRAMEBUFFER,U.COLOR_ATTACHMENT0,U.TEXTURE_CUBE_MAP_POSITIVE_X+Y,Fe.__webglTexture,ae)}else if(Oe){const Fe=Y;for(let We=0;We<y.textures.length;We++){const je=A.get(y.textures[We]);U.framebufferTextureLayer(U.FRAMEBUFFER,U.COLOR_ATTACHMENT0+We,je.__webglTexture,ae,Fe)}}else if(y!==null&&ae!==0){const Fe=A.get(y.texture);U.framebufferTexture2D(U.FRAMEBUFFER,U.COLOR_ATTACHMENT0,U.TEXTURE_2D,Fe.__webglTexture,ae)}q=-1},this.readRenderTargetPixels=function(y,Y,ae,ne,se,Oe,ze,Fe=0){if(!(y&&y.isWebGLRenderTarget)){gt("WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");return}let We=A.get(y).__webglFramebuffer;if(y.isWebGLCubeRenderTarget&&ze!==void 0&&(We=We[ze]),We){oe.bindFramebuffer(U.FRAMEBUFFER,We);try{const je=y.textures[Fe],lt=je.format,dt=je.type;if(y.textures.length>1&&U.readBuffer(U.COLOR_ATTACHMENT0+Fe),!Ce.textureFormatReadable(lt)){gt("WebGLRenderer.readRenderTargetPixels: renderTarget is not in RGBA or implementation defined format.");return}if(!Ce.textureTypeReadable(dt)){gt("WebGLRenderer.readRenderTargetPixels: renderTarget is not in UnsignedByteType or implementation defined type.");return}Y>=0&&Y<=y.width-ne&&ae>=0&&ae<=y.height-se&&U.readPixels(Y,ae,ne,se,W.convert(lt),W.convert(dt),Oe)}finally{const je=G!==null?A.get(G).__webglFramebuffer:null;oe.bindFramebuffer(U.FRAMEBUFFER,je)}}},this.readRenderTargetPixelsAsync=async function(y,Y,ae,ne,se,Oe,ze,Fe=0){if(!(y&&y.isWebGLRenderTarget))throw new Error("THREE.WebGLRenderer.readRenderTargetPixels: renderTarget is not THREE.WebGLRenderTarget.");let We=A.get(y).__webglFramebuffer;if(y.isWebGLCubeRenderTarget&&ze!==void 0&&(We=We[ze]),We)if(Y>=0&&Y<=y.width-ne&&ae>=0&&ae<=y.height-se){oe.bindFramebuffer(U.FRAMEBUFFER,We);const je=y.textures[Fe],lt=je.format,dt=je.type;if(y.textures.length>1&&U.readBuffer(U.COLOR_ATTACHMENT0+Fe),!Ce.textureFormatReadable(lt))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in RGBA or implementation defined format.");if(!Ce.textureTypeReadable(dt))throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: renderTarget is not in UnsignedByteType or implementation defined type.");const Ze=U.createBuffer();U.bindBuffer(U.PIXEL_PACK_BUFFER,Ze),U.bufferData(U.PIXEL_PACK_BUFFER,Oe.byteLength,U.STREAM_READ),U.readPixels(Y,ae,ne,se,W.convert(lt),W.convert(dt),0);const Ct=G!==null?A.get(G).__webglFramebuffer:null;oe.bindFramebuffer(U.FRAMEBUFFER,Ct);const Gt=U.fenceSync(U.SYNC_GPU_COMMANDS_COMPLETE,0);return U.flush(),await nM(U,Gt,4),U.bindBuffer(U.PIXEL_PACK_BUFFER,Ze),U.getBufferSubData(U.PIXEL_PACK_BUFFER,0,Oe),U.deleteBuffer(Ze),U.deleteSync(Gt),Oe}else throw new Error("THREE.WebGLRenderer.readRenderTargetPixelsAsync: requested read bounds are out of range.")},this.copyFramebufferToTexture=function(y,Y=null,ae=0){const ne=Math.pow(2,-ae),se=Math.floor(y.image.width*ne),Oe=Math.floor(y.image.height*ne),ze=Y!==null?Y.x:0,Fe=Y!==null?Y.y:0;S.setTexture2D(y,0),U.copyTexSubImage2D(U.TEXTURE_2D,ae,0,0,ze,Fe,se,Oe),oe.unbindTexture()};const ig=U.createFramebuffer(),sg=U.createFramebuffer();this.copyTextureToTexture=function(y,Y,ae=null,ne=null,se=0,Oe=0){let ze,Fe,We,je,lt,dt,Ze,Ct,Gt;const Ft=y.isCompressedTexture?y.mipmaps[Oe]:y.image;if(ae!==null)ze=ae.max.x-ae.min.x,Fe=ae.max.y-ae.min.y,We=ae.isBox3?ae.max.z-ae.min.z:1,je=ae.min.x,lt=ae.min.y,dt=ae.isBox3?ae.min.z:0;else{const Ht=Math.pow(2,-se);ze=Math.floor(Ft.width*Ht),Fe=Math.floor(Ft.height*Ht),y.isDataArrayTexture?We=Ft.depth:y.isData3DTexture?We=Math.floor(Ft.depth*Ht):We=1,je=0,lt=0,dt=0}ne!==null?(Ze=ne.x,Ct=ne.y,Gt=ne.z):(Ze=0,Ct=0,Gt=0);const Rt=W.convert(Y.format),tn=W.convert(Y.type);let ke;Y.isData3DTexture?(S.setTexture3D(Y,0),ke=U.TEXTURE_3D):Y.isDataArrayTexture||Y.isCompressedArrayTexture?(S.setTexture2DArray(Y,0),ke=U.TEXTURE_2D_ARRAY):(S.setTexture2D(Y,0),ke=U.TEXTURE_2D),oe.activeTexture(U.TEXTURE0),oe.pixelStorei(U.UNPACK_FLIP_Y_WEBGL,Y.flipY),oe.pixelStorei(U.UNPACK_PREMULTIPLY_ALPHA_WEBGL,Y.premultiplyAlpha),oe.pixelStorei(U.UNPACK_ALIGNMENT,Y.unpackAlignment);const yn=oe.getParameter(U.UNPACK_ROW_LENGTH),mt=oe.getParameter(U.UNPACK_IMAGE_HEIGHT),Rn=oe.getParameter(U.UNPACK_SKIP_PIXELS),qn=oe.getParameter(U.UNPACK_SKIP_ROWS),ki=oe.getParameter(U.UNPACK_SKIP_IMAGES);oe.pixelStorei(U.UNPACK_ROW_LENGTH,Ft.width),oe.pixelStorei(U.UNPACK_IMAGE_HEIGHT,Ft.height),oe.pixelStorei(U.UNPACK_SKIP_PIXELS,je),oe.pixelStorei(U.UNPACK_SKIP_ROWS,lt),oe.pixelStorei(U.UNPACK_SKIP_IMAGES,dt);const Fs=y.isDataArrayTexture||y.isData3DTexture,Pt=Y.isDataArrayTexture||Y.isData3DTexture;if(y.isDepthTexture){const Ht=A.get(y),Vi=A.get(Y),Lt=A.get(Ht.__renderTarget),zi=A.get(Vi.__renderTarget);oe.bindFramebuffer(U.READ_FRAMEBUFFER,Lt.__webglFramebuffer),oe.bindFramebuffer(U.DRAW_FRAMEBUFFER,zi.__webglFramebuffer);for(let Os=0;Os<We;Os++)Fs&&(U.framebufferTextureLayer(U.READ_FRAMEBUFFER,U.COLOR_ATTACHMENT0,A.get(y).__webglTexture,se,dt+Os),U.framebufferTextureLayer(U.DRAW_FRAMEBUFFER,U.COLOR_ATTACHMENT0,A.get(Y).__webglTexture,Oe,Gt+Os)),U.blitFramebuffer(je,lt,ze,Fe,Ze,Ct,ze,Fe,U.DEPTH_BUFFER_BIT,U.NEAREST);oe.bindFramebuffer(U.READ_FRAMEBUFFER,null),oe.bindFramebuffer(U.DRAW_FRAMEBUFFER,null)}else if(se!==0||y.isRenderTargetTexture||A.has(y)){const Ht=A.get(y),Vi=A.get(Y);oe.bindFramebuffer(U.READ_FRAMEBUFFER,ig),oe.bindFramebuffer(U.DRAW_FRAMEBUFFER,sg);for(let Lt=0;Lt<We;Lt++)Fs?U.framebufferTextureLayer(U.READ_FRAMEBUFFER,U.COLOR_ATTACHMENT0,Ht.__webglTexture,se,dt+Lt):U.framebufferTexture2D(U.READ_FRAMEBUFFER,U.COLOR_ATTACHMENT0,U.TEXTURE_2D,Ht.__webglTexture,se),Pt?U.framebufferTextureLayer(U.DRAW_FRAMEBUFFER,U.COLOR_ATTACHMENT0,Vi.__webglTexture,Oe,Gt+Lt):U.framebufferTexture2D(U.DRAW_FRAMEBUFFER,U.COLOR_ATTACHMENT0,U.TEXTURE_2D,Vi.__webglTexture,Oe),se!==0?U.blitFramebuffer(je,lt,ze,Fe,Ze,Ct,ze,Fe,U.COLOR_BUFFER_BIT,U.NEAREST):Pt?U.copyTexSubImage3D(ke,Oe,Ze,Ct,Gt+Lt,je,lt,ze,Fe):U.copyTexSubImage2D(ke,Oe,Ze,Ct,je,lt,ze,Fe);oe.bindFramebuffer(U.READ_FRAMEBUFFER,null),oe.bindFramebuffer(U.DRAW_FRAMEBUFFER,null)}else Pt?y.isDataTexture||y.isData3DTexture?U.texSubImage3D(ke,Oe,Ze,Ct,Gt,ze,Fe,We,Rt,tn,Ft.data):Y.isCompressedArrayTexture?U.compressedTexSubImage3D(ke,Oe,Ze,Ct,Gt,ze,Fe,We,Rt,Ft.data):U.texSubImage3D(ke,Oe,Ze,Ct,Gt,ze,Fe,We,Rt,tn,Ft):y.isDataTexture?U.texSubImage2D(U.TEXTURE_2D,Oe,Ze,Ct,ze,Fe,Rt,tn,Ft.data):y.isCompressedTexture?U.compressedTexSubImage2D(U.TEXTURE_2D,Oe,Ze,Ct,Ft.width,Ft.height,Rt,Ft.data):U.texSubImage2D(U.TEXTURE_2D,Oe,Ze,Ct,ze,Fe,Rt,tn,Ft);oe.pixelStorei(U.UNPACK_ROW_LENGTH,yn),oe.pixelStorei(U.UNPACK_IMAGE_HEIGHT,mt),oe.pixelStorei(U.UNPACK_SKIP_PIXELS,Rn),oe.pixelStorei(U.UNPACK_SKIP_ROWS,qn),oe.pixelStorei(U.UNPACK_SKIP_IMAGES,ki),Oe===0&&Y.generateMipmaps&&U.generateMipmap(ke),oe.unbindTexture()},this.initRenderTarget=function(y){A.get(y).__webglFramebuffer===void 0&&S.setupRenderTarget(y)},this.initTexture=function(y){y.isCubeTexture?S.setTextureCube(y,0):y.isData3DTexture?S.setTexture3D(y,0):y.isDataArrayTexture||y.isCompressedArrayTexture?S.setTexture2DArray(y,0):S.setTexture2D(y,0),oe.unbindTexture()},this.resetState=function(){Z=0,ee=0,G=null,oe.reset(),Re.reset()},typeof __THREE_DEVTOOLS__<"u"&&__THREE_DEVTOOLS__.dispatchEvent(new CustomEvent("observe",{detail:this}))}get coordinateSystem(){return oi}get outputColorSpace(){return this._outputColorSpace}set outputColorSpace(e){this._outputColorSpace=e;const n=this.getContext();n.drawingBufferColorSpace=ht._getDrawingBufferColorSpace(e),n.unpackColorSpace=ht._getUnpackColorSpace()}}const tA={class:"attitude-overlay"},nA={class:"attitude-label yaw"},iA={class:"attitude-label pitch"},sA={class:"attitude-label roll"},rA=Sn({__name:"AttitudeBall",props:{yaw:{type:Number,default:0},pitch:{type:Number,default:0},roll:{type:Number,default:0}},setup(t){const e=t,n=Ie(),i=Ie();let s,r,o,a,l,c;const u=M=>M.toFixed(1),f=()=>{if(!i.value||!n.value)return;const M=n.value.clientWidth,_=n.value.clientHeight;s=new DM,s.background=new _t(16447989),r=new Dn(45,M/_,.1,1e3),r.position.set(0,0,5),r.lookAt(0,0,0),o=new eA({canvas:i.value,antialias:!0,alpha:!0}),o.setSize(M,_),o.setPixelRatio(Math.min(window.devicePixelRatio,2));const m=new Ta(1,32,32),v=new KM({color:12937802,shininess:30,transparent:!0,opacity:.8});a=new Jt(m,v),s.add(a);const w=new Ta(1.01,16,16),b=new sr({color:9078912,wireframe:!0,transparent:!0,opacity:.3}),L=new Jt(w,b);a.add(L),l=new Hr,a.add(l);const C=new fr(.02,.02,2.5,8),T=new sr({color:15158332}),x=new Jt(C,T);x.rotation.z=Math.PI/2,l.add(x);const E=new no(.08,.2,8),V=new Jt(E,T);V.position.x=1.35,V.rotation.z=-Math.PI/2,l.add(V);const D=new fr(.02,.02,2.5,8),F=new sr({color:3447003}),Z=new Jt(D,F);l.add(Z);const ee=new no(.08,.2,8),G=new Jt(ee,F);G.position.y=1.35,l.add(G);const q=new fr(.02,.02,2.5,8),k=new sr({color:2600544}),I=new Jt(q,k);I.rotation.x=Math.PI/2,l.add(I);const R=new no(.08,.2,8),re=new Jt(R,k);re.position.z=1.35,re.rotation.x=-Math.PI/2,l.add(re);const Me=new ny(16777215,.6);s.add(Me);const he=new ty(16777215,.8);he.position.set(5,5,5),s.add(he),d()},d=()=>{c=requestAnimationFrame(d),o.render(s,r)},p=()=>{if(!a)return;const M=Ml.degToRad(e.yaw),_=Ml.degToRad(e.pitch),m=Ml.degToRad(e.roll);a.rotation.set(m,M,-_,"YZX")},g=()=>{if(!n.value||!r||!o)return;const M=n.value.clientWidth,_=n.value.clientHeight;r.aspect=M/_,r.updateProjectionMatrix(),o.setSize(M,_)};return us(()=>{f(),window.addEventListener("resize",g)}),Ns(()=>{window.removeEventListener("resize",g),c&&cancelAnimationFrame(c),o&&o.dispose()}),zn([()=>e.yaw,()=>e.pitch,()=>e.roll],p),(M,_)=>(X(),K("div",{class:"attitude-ball",ref_key:"containerRef",ref:n},[h("canvas",{ref_key:"canvasRef",ref:i},null,512),h("div",tA,[h("div",nA,[_[0]||(_[0]=h("span",{class:"label"},"Yaw",-1)),h("strong",null,le(u(t.yaw))+"°",1)]),h("div",iA,[_[1]||(_[1]=h("span",{class:"label"},"Pitch",-1)),h("strong",null,le(u(t.pitch))+"°",1)]),h("div",sA,[_[2]||(_[2]=h("span",{class:"label"},"Roll",-1)),h("strong",null,le(u(t.roll))+"°",1)])])],512))}});const oA=Mn(rA,[["__scopeId","data-v-222f5966"]]),aA={class:"gimbal-view"},lA={class:"page-heading"},cA={class:"heading-actions"},uA={class:"console-grid"},dA={class:"attitude-3d"},fA={class:"attitude-stack"},hA={class:"axis-label"},pA={class:"axis-value font-mono"},mA={class:"axis-track"},gA={class:"control-column"},_A={class:"control-stack"},vA={class:"control-header"},xA={class:"axis-name"},SA=["onUpdate:modelValue"],MA=["onUpdate:modelValue"],yA={class:"control-group velocity-group"},bA={class:"control-header"},EA={class:"velocity-value"},TA={class:"footer-actions"},AA={class:"preset-grid"},wA=["onClick"],CA={class:"preset-name"},RA={class:"preset-desc"},Sh="gimbal_settings",PA=Sn({__name:"GimbalView",setup(t){const e=Er();function n(){try{const L=localStorage.getItem(Sh);if(L){const C=JSON.parse(L);return{yaw:Number(C.yaw??0),pitch:Number(C.pitch??0),roll:Number(C.roll??0),velocity:Number(C.velocity??5)}}}catch(L){console.error("Failed to load gimbal settings:",L)}return{yaw:0,pitch:0,roll:0,velocity:5}}function i(L){try{localStorage.setItem(Sh,JSON.stringify(L))}catch(C){console.error("Failed to save gimbal settings:",C)}}const s=n(),r=Ie(s.yaw),o=Ie(s.pitch),a=Ie(s.roll),l=Ie(s.velocity),c=[{key:"home",label:"归零",description:"0 / 0 / 0"},{key:"level",label:"水平",description:"保持水平"},{key:"look_up",label:"仰视",description:"Pitch -30°"},{key:"look_down",label:"俯视",description:"Pitch 30°"},{key:"look_left",label:"左转",description:"Yaw -30°"},{key:"look_right",label:"右转",description:"Yaw 30°"}],u=Xe(()=>[{key:"yaw",label:"Yaw",value:e.gimbal.yaw},{key:"pitch",label:"Pitch",value:e.gimbal.pitch},{key:"roll",label:"Roll",value:e.gimbal.roll}]),f=Xe(()=>[{key:"yaw",label:"Yaw",model:r},{key:"pitch",label:"Pitch",model:o},{key:"roll",label:"Roll",model:a}]);zn([r,o,a,l],([L,C,T,x])=>{i({yaw:L,pitch:C,roll:T,velocity:x})});function d(L){return Math.max(-30,Math.min(30,Number.isFinite(L)?L:0))}function p(L){return(d(L)+30)/60*100}function g(L,C){Nt.send(L,C)||e.addLog(`${L} 发送失败：WebSocket 未连接`,"error")}function M(){const L=d(r.value),C=d(o.value),T=d(a.value);r.value=L,o.value=C,a.value=T,g("gimbal.set_multi",{positions:{yaw:L,pitch:C,roll:T},velocity:Number(l.value)||5})}function _(){r.value=0,o.value=0,a.value=0,g("gimbal.home")}function m(L){if(L==="home"){_();return}const T={level:{yaw:0,pitch:0,roll:0},look_up:{yaw:0,pitch:-30,roll:0},look_down:{yaw:0,pitch:30,roll:0},look_left:{yaw:-30,pitch:0,roll:0},look_right:{yaw:30,pitch:0,roll:0}}[L];r.value=T.yaw,o.value=T.pitch,a.value=T.roll,g("gimbal.set_multi",{positions:T,velocity:Number(l.value)||5})}function v(){g("gimbal.stop")}function w(){g("gimbal.enable")}function b(){g("gimbal.disable")}return(L,C)=>(X(),K("div",aA,[h("section",lA,[C[4]||(C[4]=h("div",null,[h("p",{class:"eyebrow"},"GIMBAL"),h("h1",null,"云台控制"),h("p",{class:"page-subtitle"},"三轴姿态控制与预设位置")],-1)),h("div",cA,[pe(B(ho),{variant:B(e).gimbal.enabled?"success":"danger",dot:""},{default:Ye(()=>[et(le(B(e).gimbal.enabled?"已使能":"未使能"),1)]),_:1},8,["variant"]),pe(B(St),{variant:"secondary",size:"sm",onClick:w,disabled:B(e).gimbal.enabled},{default:Ye(()=>[...C[1]||(C[1]=[et(" 使能 ",-1)])]),_:1},8,["disabled"]),pe(B(St),{variant:"secondary",size:"sm",onClick:b,disabled:!B(e).gimbal.enabled},{default:Ye(()=>[...C[2]||(C[2]=[et(" 失能 ",-1)])]),_:1},8,["disabled"]),pe(B(St),{variant:"danger",size:"sm",onClick:v},{default:Ye(()=>[pe(B($e),{name:"stop",size:"sm"}),C[3]||(C[3]=et(" 停止 ",-1))]),_:1})])]),h("section",uA,[pe(B(_l),{class:"readout-card"},{header:Ye(()=>[...C[5]||(C[5]=[h("div",{class:"section-title"},[h("h3",null,"实时姿态"),h("p",null,"Yaw / Pitch / Roll feedback")],-1)])]),default:Ye(()=>[h("div",dA,[pe(oA,{yaw:B(e).gimbal.yaw,pitch:B(e).gimbal.pitch,roll:B(e).gimbal.roll},null,8,["yaw","pitch","roll"])]),h("div",fA,[(X(!0),K(Ve,null,At(u.value,T=>(X(),K("div",{key:T.key,class:"attitude-row"},[h("div",hA,[h("span",{class:Ge(["axis-dot",T.key])},null,2),h("span",null,le(T.label),1)]),h("div",pA,le(T.value.toFixed(2))+"°",1),h("div",mA,[h("span",{style:Ci({width:p(T.value)+"%"})},null,4)])]))),128))])]),_:1}),h("div",gA,[pe(B(_l),{class:"control-card"},{header:Ye(()=>[...C[6]||(C[6]=[h("div",{class:"section-title"},[h("h3",null,"目标位置"),h("p",null,"设置云台三轴目标角度")],-1)])]),footer:Ye(()=>[h("div",TA,[pe(B(St),{variant:"ghost",size:"sm",onClick:_},{default:Ye(()=>[...C[8]||(C[8]=[et("归零",-1)])]),_:1}),pe(B(St),{variant:"primary",onClick:M},{default:Ye(()=>[...C[9]||(C[9]=[et("执行位置设置",-1)])]),_:1})])]),default:Ye(()=>[h("div",_A,[(X(!0),K(Ve,null,At(f.value,T=>(X(),K("div",{key:T.key,class:"control-group"},[h("div",vA,[h("span",{class:Ge(["axis-indicator",T.key])},null,2),h("span",xA,le(T.label),1),bt(h("input",{type:"number",min:"-30",max:"30",step:"0.1","onUpdate:modelValue":x=>T.model.value=x,class:"axis-input"},null,8,SA),[[Wt,T.model.value,void 0,{number:!0}]])]),bt(h("input",{type:"range",min:"-30",max:"30",step:"0.1","onUpdate:modelValue":x=>T.model.value=x,class:Ge(["axis-slider",T.key])},null,10,MA),[[Wt,T.model.value,void 0,{number:!0}]])]))),128)),h("div",yA,[h("div",bA,[C[7]||(C[7]=h("span",{class:"velocity-label"},"运动速度",-1)),h("span",EA,le(l.value.toFixed(1))+"°/s",1)]),bt(h("input",{type:"range",min:"0.1",max:"20",step:"0.1","onUpdate:modelValue":C[0]||(C[0]=T=>l.value=T),class:"velocity-slider"},null,512),[[Wt,l.value,void 0,{number:!0}]])])])]),_:1}),pe(B(_l),{class:"preset-card"},{header:Ye(()=>[...C[10]||(C[10]=[h("div",{class:"section-title"},[h("h3",null,"预设位置"),h("p",null,"快速切换常用姿态")],-1)])]),default:Ye(()=>[h("div",AA,[(X(),K(Ve,null,At(c,T=>h("button",{key:T.key,class:"preset-button",onClick:x=>m(T.key)},[h("span",CA,le(T.label),1),h("span",RA,le(T.description),1)],8,wA)),64))])]),_:1})])])]))}});const IA=Mn(PA,[["__scopeId","data-v-4b2a4328"]]),LA={class:"lift-view"},DA={class:"page-heading"},NA={class:"heading-actions"},UA={class:"control-grid"},FA={class:"panel"},OA={class:"height-readouts"},BA={class:"height-main"},kA={class:"height-target"},VA={class:"height-scale"},zA={class:"progress-track"},GA={class:"limit-badges"},HA={key:0,class:"limit-badge"},WA={class:"panel"},$A={class:"control-body"},XA={class:"control-group"},qA={class:"input-row"},YA={class:"control-group"},jA={class:"input-row"},KA={class:"action-row"},ZA={class:"manual-controls"},JA={class:"panel preset-panel"},QA={class:"preset-row"},ew=["onClick"],Mh="lift_settings",tw=Sn({__name:"LiftView",setup(t){const e=Er();function n(){try{const m=localStorage.getItem(Mh);if(m){const v=JSON.parse(m);return{position:Number(v.position??0),speed:Number(v.speed??500)}}}catch{}return{position:0,speed:500}}function i(m){try{localStorage.setItem(Mh,JSON.stringify(m))}catch{}}const s=n(),r=Ie(s.position),o=Ie(s.speed);zn([r,o],([m,v])=>{i({position:m,speed:v})});const a=()=>(Math.max(-500,Math.min(1e3,e.lift.position_mm))+500)/1500*100,l=[{name:"最低位",value:0},{name:"低位",value:250},{name:"中位",value:500},{name:"高位",value:750},{name:"最高位",value:1e3}];function c(){Nt.send("lift.move_to",{position_mm:Number(r.value),speed:Math.round(o.value)})}function u(m){r.value=m,Nt.send("lift.move_to",{position_mm:m,speed:Math.round(o.value)})}function f(){r.value=0,Nt.send("lift.move_to",{position_mm:0,speed:Math.round(o.value)})}let d=null;function p(m){g();const v=m==="up"?10:-10;d=setInterval(()=>{const w=Math.max(-500,Math.min(1e3,e.lift.position_mm+v));Nt.send("lift.move_to",{position_mm:w,speed:Math.round(o.value)})},100)}function g(){d&&(clearInterval(d),d=null),Nt.send("lift.stop")}function M(){Nt.send("lift.enable")}function _(){Nt.send("lift.disable")}return Ns(()=>{d&&(clearInterval(d),d=null)}),(m,v)=>(X(),K("div",LA,[h("header",DA,[v[9]||(v[9]=h("div",null,[h("p",{class:"eyebrow"},"LIFT"),h("h1",null,"升降控制"),h("p",{class:"subtitle"},"高度 0–1000 mm，支持负位")],-1)),h("div",NA,[pe(B(ho),{variant:B(e).lift.enabled?"success":"danger",dot:""},{default:Ye(()=>[et(le(B(e).lift.enabled?"已使能":"已失能"),1)]),_:1},8,["variant"]),pe(B(St),{variant:"secondary",size:"sm",onClick:M,disabled:B(e).lift.enabled},{default:Ye(()=>[...v[6]||(v[6]=[et("使能",-1)])]),_:1},8,["disabled"]),pe(B(St),{variant:"secondary",size:"sm",onClick:_,disabled:!B(e).lift.enabled},{default:Ye(()=>[...v[7]||(v[7]=[et("失能",-1)])]),_:1},8,["disabled"]),pe(B(St),{variant:"danger",size:"sm",onClick:g},{default:Ye(()=>[pe(B($e),{name:"stop",size:"sm"}),v[8]||(v[8]=et(" 停止 ",-1))]),_:1})])]),h("div",UA,[h("section",FA,[v[14]||(v[14]=h("div",{class:"panel-header"},[h("div",null,[h("h2",null,"高度反馈"),h("span",null,"当前位置与目标")])],-1)),h("div",OA,[h("div",BA,[v[10]||(v[10]=h("span",{class:"readout-label"},"当前高度",-1)),h("strong",{class:Ge(["readout-value",{negative:B(e).lift.position_mm<0}])},le(B(e).lift.position_mm.toFixed(1))+" mm ",3)]),h("div",kA,[v[11]||(v[11]=h("span",{class:"readout-label"},"目标高度",-1)),h("span",{class:Ge(["readout-value-sub",{negative:B(e).lift.target_mm<0}])},le(B(e).lift.target_mm.toFixed(1))+" mm ",3)])]),h("div",VA,[h("div",zA,[h("div",{class:"progress-fill",style:Ci({width:a+"%"})},null,4)]),v[12]||(v[12]=h("div",{class:"scale-row"},[h("span",null,"-500"),h("span",null,"0"),h("span",null,"500"),h("span",null,"1000")],-1))]),h("div",GA,[v[13]||(v[13]=h("span",{class:"limit-badge"},"范围 -500 – 1000 mm",-1)),B(e).lift.position_mm<0?(X(),K("span",HA,"负位置")):it("",!0)])]),h("section",WA,[v[19]||(v[19]=h("div",{class:"panel-header"},[h("div",null,[h("h2",null,"控制输入"),h("span",null,"位置与速度设置")])],-1)),h("div",$A,[h("div",XA,[v[15]||(v[15]=h("label",null,"目标位置 (mm)",-1)),h("div",qA,[bt(h("input",{type:"range",min:"-500",max:"1000",step:"1","onUpdate:modelValue":v[0]||(v[0]=w=>r.value=w)},null,512),[[Wt,r.value,void 0,{number:!0}]]),bt(h("input",{type:"number","onUpdate:modelValue":v[1]||(v[1]=w=>r.value=w),class:Ge(["num-input",{negative:r.value<0}])},null,2),[[Wt,r.value,void 0,{number:!0}]])])]),h("div",YA,[v[16]||(v[16]=h("label",null,"速度",-1)),h("div",jA,[bt(h("input",{type:"range",min:"1",max:"1200",step:"10","onUpdate:modelValue":v[2]||(v[2]=w=>o.value=w)},null,512),[[Wt,o.value,void 0,{number:!0}]]),bt(h("input",{type:"number","onUpdate:modelValue":v[3]||(v[3]=w=>o.value=w),class:"num-input"},null,512),[[Wt,o.value,void 0,{number:!0}]])])]),h("div",KA,[h("div",ZA,[h("button",{class:"btn-manual btn-up",onMousedown:v[4]||(v[4]=w=>p("up")),onMouseup:g,onMouseleave:g},"▲ 上升",32),h("button",{class:"btn-manual btn-down",onMousedown:v[5]||(v[5]=w=>p("down")),onMouseup:g,onMouseleave:g},"▼ 下降",32)]),pe(B(St),{variant:"primary",onClick:c},{default:Ye(()=>[...v[17]||(v[17]=[et("移动到目标",-1)])]),_:1}),pe(B(St),{variant:"ghost",onClick:f},{default:Ye(()=>[pe(B($e),{name:"home",size:"sm"}),v[18]||(v[18]=et(" 归零 ",-1))]),_:1})])])])]),h("section",JA,[v[20]||(v[20]=h("div",{class:"panel-header"},[h("h2",null,"常用高度")],-1)),h("div",QA,[(X(),K(Ve,null,At(l,w=>h("button",{key:w.value,class:"preset-btn",onClick:b=>u(w.value)},[h("span",null,le(w.name),1),h("small",null,le(w.value)+" mm",1)],8,ew)),64))])])]))}});const nw=Mn(tw,[["__scopeId","data-v-0701ee0d"]]),iw={class:"chassis-view"},sw={class:"page-heading"},rw={class:"heading-actions"},ow={class:"gear-badge"},aw={class:"state-strip"},lw={class:"strip-item"},cw={class:"strip-meta"},uw={class:"strip-item"},dw={class:"strip-item"},fw={class:"strip-item"},hw={class:"strip-item wide"},pw={class:"control-grid"},mw={class:"panel"},gw={class:"motion-area"},_w={class:"dpad"},vw={class:"dpad-row"},xw={class:"dpad-row"},Sw={class:"dpad-row"},Mw={class:"speed-presets"},yw={class:"panel"},bw={class:"param-area"},Ew={class:"control-group"},Tw={class:"input-row"},Aw={class:"control-group"},ww={class:"input-row"},Cw={class:"steering-presets"},Rw={class:"panel-footer"},yh="chassis_settings",Pw=Sn({__name:"ChassisView",setup(t){const e=Er();function n(){try{const p=localStorage.getItem(yh);if(p){const g=JSON.parse(p);return{speed:g.speed??.5,steering:g.steering??0}}}catch{}return{speed:.5,steering:0}}function i(p){try{localStorage.setItem(yh,JSON.stringify(p))}catch{}}const s=n(),r=Ie(s.speed),o=Ie(s.steering),a=Ie(null);zn([r,o],([p,g])=>{i({speed:p,steering:g})});function l(p){a.value=p;let g=0;p==="left"?g=-o.value:p==="right"&&(g=o.value),Nt.send("chassis.move",{direction:p==="forward"?"forward":p==="backward"?"backward":"forward",speed:r.value,steering:g})}function c(){a.value=null,Nt.send("chassis.stop")}function u(p){r.value=p}function f(p){o.value=p}function d(){Nt.send("chassis.reset_odometry")}return(p,g)=>(X(),K("div",iw,[h("header",sw,[g[16]||(g[16]=h("div",null,[h("p",{class:"eyebrow"},"CHASSIS"),h("h1",null,"底盘控制"),h("p",{class:"subtitle"},"速度、转向、档位与里程控制")],-1)),h("div",rw,[h("span",ow,le(B(e).chassis.gear),1),pe(B(St),{variant:"danger",size:"sm",onClick:c},{default:Ye(()=>[pe(B($e),{name:"stop",size:"sm"}),g[15]||(g[15]=et(" 停止 ",-1))]),_:1})])]),h("section",aw,[h("div",lw,[g[17]||(g[17]=h("span",{class:"strip-label"},"电池",-1)),h("strong",null,le(B(e).chassis.battery_soc.toFixed(0))+"%",1),h("span",cw,le(B(e).chassis.battery_voltage.toFixed(1))+"V",1)]),h("div",uw,[g[18]||(g[18]=h("span",{class:"strip-label"},"档位",-1)),h("strong",null,le(B(e).chassis.gear),1)]),h("div",dw,[g[19]||(g[19]=h("span",{class:"strip-label"},"速度",-1)),h("strong",null,le(B(e).chassis.speed.toFixed(2))+" m/s",1)]),h("div",fw,[g[20]||(g[20]=h("span",{class:"strip-label"},"转向",-1)),h("strong",null,le(B(e).chassis.steering.toFixed(1))+"°",1)]),h("div",hw,[g[21]||(g[21]=h("span",{class:"strip-label"},"里程",-1)),h("strong",null,"X "+le(B(e).chassis.odom_x.toFixed(2))+" Y "+le(B(e).chassis.odom_y.toFixed(2))+" θ "+le(B(e).chassis.odom_theta.toFixed(1))+"°",1)])]),h("div",pw,[h("section",mw,[g[26]||(g[26]=h("div",{class:"panel-header"},[h("h2",null,"运动控制")],-1)),h("div",gw,[h("div",_w,[h("div",vw,[h("button",{class:Ge(["dpad-btn",{active:a.value==="forward"}]),onMousedown:g[0]||(g[0]=M=>l("forward")),onMouseup:c,onMouseleave:c},"▲",34)]),h("div",xw,[h("button",{class:Ge(["dpad-btn",{active:a.value==="left"}]),onMousedown:g[1]||(g[1]=M=>l("left")),onMouseup:c,onMouseleave:c},"◀",34),h("button",{class:"dpad-btn stop",onClick:c},"■"),h("button",{class:Ge(["dpad-btn",{active:a.value==="right"}]),onMousedown:g[2]||(g[2]=M=>l("right")),onMouseup:c,onMouseleave:c},"▶",34)]),h("div",Sw,[h("button",{class:Ge(["dpad-btn",{active:a.value==="backward"}]),onMousedown:g[3]||(g[3]=M=>l("backward")),onMouseup:c,onMouseleave:c},"▼",34)])]),h("div",Mw,[pe(B(St),{variant:"secondary",size:"sm",onClick:g[4]||(g[4]=M=>u(.1))},{default:Ye(()=>[...g[22]||(g[22]=[et("低速 0.1",-1)])]),_:1}),pe(B(St),{variant:"secondary",size:"sm",onClick:g[5]||(g[5]=M=>u(.5))},{default:Ye(()=>[...g[23]||(g[23]=[et("中速 0.5",-1)])]),_:1}),pe(B(St),{variant:"secondary",size:"sm",onClick:g[6]||(g[6]=M=>u(1))},{default:Ye(()=>[...g[24]||(g[24]=[et("高速 1.0",-1)])]),_:1}),pe(B(St),{variant:"secondary",size:"sm",onClick:g[7]||(g[7]=M=>u(2))},{default:Ye(()=>[...g[25]||(g[25]=[et("极速 2.0",-1)])]),_:1})])])]),h("section",yw,[g[33]||(g[33]=h("div",{class:"panel-header"},[h("h2",null,"参数控制")],-1)),h("div",bw,[h("div",Ew,[h("label",null,"速度 ("+le(r.value.toFixed(1))+" m/s)",1),h("div",Tw,[bt(h("input",{type:"range",min:"0",max:"2",step:"0.1","onUpdate:modelValue":g[8]||(g[8]=M=>r.value=M)},null,512),[[Wt,r.value,void 0,{number:!0}]])])]),h("div",Aw,[h("label",null,"转向角 ("+le(o.value)+"°)",1),h("div",ww,[bt(h("input",{type:"range",min:"-30",max:"30",step:"1","onUpdate:modelValue":g[9]||(g[9]=M=>o.value=M)},null,512),[[Wt,o.value,void 0,{number:!0}]])]),h("div",Cw,[pe(B(St),{variant:"secondary",size:"sm",onClick:g[10]||(g[10]=M=>f(-30))},{default:Ye(()=>[...g[27]||(g[27]=[et("-30°",-1)])]),_:1}),pe(B(St),{variant:"secondary",size:"sm",onClick:g[11]||(g[11]=M=>f(-15))},{default:Ye(()=>[...g[28]||(g[28]=[et("-15°",-1)])]),_:1}),pe(B(St),{variant:"secondary",size:"sm",onClick:g[12]||(g[12]=M=>f(0))},{default:Ye(()=>[...g[29]||(g[29]=[et("0°",-1)])]),_:1}),pe(B(St),{variant:"secondary",size:"sm",onClick:g[13]||(g[13]=M=>f(15))},{default:Ye(()=>[...g[30]||(g[30]=[et("+15°",-1)])]),_:1}),pe(B(St),{variant:"secondary",size:"sm",onClick:g[14]||(g[14]=M=>f(30))},{default:Ye(()=>[...g[31]||(g[31]=[et("+30°",-1)])]),_:1})])])]),h("div",Rw,[pe(B(St),{variant:"ghost",size:"sm",onClick:d},{default:Ye(()=>[...g[32]||(g[32]=[et("重置里程计",-1)])]),_:1})])])])]))}});const Iw=Mn(Pw,[["__scopeId","data-v-d91588a1"]]),jm=Wa("toast",()=>{const t=Ie([]),e=Xe(()=>t.value);function n(c,u,f,d=3e3){const p=Date.now().toString(36)+Math.random().toString(36).substr(2),g={id:p,type:c,title:u,message:f,duration:d};return t.value.push(g),d>0&&setTimeout(()=>{a(p)},d),p}function i(c,u,f){return n("success",c,u,f)}function s(c,u,f){return n("error",c,u,f||5e3)}function r(c,u,f){return n("warning",c,u,f)}function o(c,u,f){return n("info",c,u,f)}function a(c){const u=t.value.findIndex(f=>f.id===c);u>-1&&t.value.splice(u,1)}function l(){t.value=[]}return{toasts:t,activeToasts:e,show:n,success:i,error:s,warning:r,info:o,remove:a,clear:l}});const Lw={class:"sensor-view"},Dw={class:"status-header"},Nw={class:"mode-text"},Uw={class:"status-text"},Fw={class:"node-count"},Ow={class:"count-value"},Bw={class:"duration-label"},kw={class:"duration-value"},Vw={key:1,class:"ros-stats"},zw={class:"ros-stat"},Gw={class:"stat-value"},Hw={class:"ros-stat"},Ww={class:"stat-value"},$w={class:"action-bar"},Xw={class:"btn-group"},qw=["disabled"],Yw=["disabled"],jw={class:"btn-group"},Kw=["disabled"],Zw=["disabled"],Jw={class:"btn-group"},Qw=["disabled"],eC=["disabled"],tC=["disabled"],nC={class:"main-grid"},iC={class:"panel ros-graph-panel"},sC={class:"panel-header"},rC={class:"panel-tabs"},oC={class:"panel-content"},aC={key:0,class:"ros-tree"},lC={key:0,class:"empty-state"},cC={class:"empty-icon"},uC={key:1,class:"tree-list"},dC=["onClick"],fC={class:"tree-toggle"},hC={class:"tree-icon"},pC=["title"],mC={key:0,class:"tree-badge"},gC={key:1,class:"tree-badge sub"},_C={key:0,class:"tree-children"},vC={key:0,class:"tree-section"},xC={class:"section-header"},SC={class:"leaf-icon"},MC=["title"],yC={key:1,class:"tree-section"},bC={class:"section-header"},EC={class:"leaf-icon"},TC=["title"],AC={key:2,class:"tree-section"},wC={class:"section-header"},CC={class:"section-icon"},RC={class:"leaf-icon"},PC=["title"],IC={key:1,class:"ros-tree"},LC={key:0,class:"empty-state"},DC={class:"empty-icon"},NC={key:1,class:"tree-list"},UC=["onClick"],FC={class:"tree-toggle"},OC={class:"tree-icon"},BC=["title"],kC=["title"],VC={key:0,class:"tree-children"},zC={key:0,class:"tree-section"},GC={class:"section-header"},HC=["title"],WC={key:1,class:"tree-section"},$C={class:"section-header"},XC=["title"],qC={key:2,class:"process-list"},YC={class:"node-icon"},jC={class:"node-process"},KC={key:0,class:"process-info"},ZC={class:"pid-badge",title:"Process ID"},JC={class:"pgid-badge",title:"Process Group ID"},QC={key:1,class:"status-badge stopped"},eR={class:"node-icon"},tR={class:"node-info"},nR={class:"node-name"},iR={class:"node-detail"},sR={class:"node-process"},rR={key:0,class:"process-info"},oR={class:"pid-badge"},aR={class:"pgid-badge"},lR={key:1,class:"status-badge stopped"},cR={class:"node-icon"},uR={class:"node-process"},dR={key:0,class:"process-info"},fR={class:"pid-badge"},hR={class:"pgid-badge"},pR={key:1,class:"status-badge stopped"},mR={class:"node-icon"},gR={class:"node-process"},_R={key:0,class:"process-info"},vR={class:"pid-badge"},xR={class:"pgid-badge"},SR={key:1,class:"status-badge stopped"},MR={class:"right-column"},yR={class:"panel recording-browser-panel"},bR={class:"panel-header"},ER=["disabled"],TR={class:"panel-content recording-browser"},AR={class:"folder-select folder-select-dropdown"},wR=["value"],CR={class:"folder-select-cards"},RR=["onClick"],PR={class:"folder-card-date"},IR={class:"folder-card-name"},LR={key:0,class:"folder-card-empty"},DR={key:0,class:"folder-contents"},NR={class:"folder-info"},UR={class:"folder-total"},FR={class:"contents-list"},OR=["onClick"],BR={class:"content-icon"},kR={class:"content-info"},VR={class:"content-name"},zR={class:"content-meta"},GR={key:0,class:"recording-badge"},HR={class:"expand-icon"},WR={key:0,class:"bag-files"},$R=["onClick"],XR={class:"bag-file-info"},qR={class:"bag-file-name"},YR={class:"bag-file-size"},jR={key:1,class:"empty-state"},KR={key:2,class:"empty-state"},ZR={key:0,class:"panel error-panel"},JR={class:"panel-header"},QR={class:"panel-content"},e2={class:"error-message"},t2={class:"panel help-panel"},n2={class:"help-summary"},i2={class:"panel-content"},s2={key:0,class:"help-item simulation-hint"},r2={__name:"SensorView",setup(t){const e=tm(),n=jm(),i=Ie(null),s=Ie("nodes"),r=new Map,o=Ie(""),a=Ie(!1),l=Ie(new Set);let c=null;const u=Xe(()=>e.isSimulation?"settings":"power"),f=Xe(()=>e.isSimulation?"模拟模式":"真实模式"),d=Xe(()=>Object.values(e.nodes));function p(k){return{sensorgps:"sensors",camera_publisher:"sensors",zed2:"sensors",camera_compress:"sensors",livox:"sensors"}[k]||"settings"}function g(k){return{stopped:"已停止",starting:"启动中",running:"运行中",error:"错误",simulation:"模拟中"}[k]||k}function M(k){if(!k)return"";const I=k.split("/");return I[I.length-1]}async function _(){a.value=!0,await e.fetchRecordingFolders(),a.value=!1}function m(){o.value?e.selectFolder(o.value):e.selectFolder(null)}function v(k){o.value=k,e.selectFolder(k)}function w(k){l.value.has(k)?l.value.delete(k):l.value.add(k)}function b(k){if(!k)return"unknown";const I=k.split("/");return I[I.length-1]}function L(k){i.value=k}function C(k){const I=r.get(k);I&&(clearTimeout(I),r.delete(k)),e.pendingCommand===k&&e.setPendingCommand(null)}function T(k,I={},R=2e4){if(e.isCommandPending)return;if(e.setPendingCommand(k),!Nt.send(k,I)){e.setPendingCommand(null),n.error("发送失败","WebSocket 未连接，命令未发送");return}const Me=setTimeout(()=>{e.pendingCommand===k&&(e.setPendingCommand(null),n.error("操作超时",`命令 ${k} 等待后端响应超时`)),r.delete(k)},R);r.set(k,Me)}function x(){T("sensor.start")}function E(){T("sensor.stop")}function V(){T("sensor.record")}function D(){T("sensor.stop_record")}function F(){T("sensor.replay",{bag_file:i.value,loop:!1})}function Z(){T("sensor.stop_replay")}function ee(){confirm("确定要强制停止所有传感器进程吗？")&&T("sensor.kill_all")}const G={},q={"sensor.start.result":"打开传感器","sensor.stop.result":"关闭传感器","sensor.record.result":"开始录制","sensor.stop_record.result":"停止录制","sensor.replay.result":"开始回放","sensor.stop_replay.result":"停止回放","sensor.kill_all.result":"强制停止"};return us(()=>{Nt.send("sensor.status"),Nt.send("sensor.subscribe"),_(),c=setInterval(()=>{e.fetchRecordingFolders(),e.selectedFolder&&e.fetchFolderContents(e.selectedFolder)},5e3),G["sensor.status"]=I=>{e.updateStatus(I)},G["sensor.status.update"]=I=>{e.updateStatus(I)},["sensor.start.result","sensor.stop.result","sensor.record.result","sensor.stop_record.result","sensor.replay.result","sensor.stop_replay.result","sensor.kill_all.result"].forEach(I=>{G[I]=R=>{C(I.replace(".result",""));const re=q[I]||"操作";R.success?(n.success(`${re}成功`,R.message),(I==="sensor.stop.result"||I==="sensor.kill_all.result")&&e.clearRecordingDuration(),I==="sensor.record.result"&&(e.lastRecordingDuration=0)):n.error(`${re}失败`,R.message||R.error||"请检查后端日志"),Nt.send("sensor.status"),I.includes("record")&&_()}}),Object.entries(G).forEach(([I,R])=>{Nt.on(I,R)})}),Ns(()=>{Object.entries(G).forEach(([k,I])=>{Nt.off(k,I)}),c&&(clearInterval(c),c=null),r.forEach(k=>clearTimeout(k)),r.clear()}),(k,I)=>(X(),K("div",Lw,[h("div",Dw,[h("div",{class:Ge(["mode-badge",B(e).mode])},[pe(B($e),{name:u.value,size:"sm"},null,8,["name"]),h("span",Nw,le(f.value),1)],2),h("div",{class:Ge(["status-info",B(e).statusClass])},[I[5]||(I[5]=h("span",{class:"status-dot"},null,-1)),h("span",Uw,le(B(e).statusText),1)],2),h("div",Fw,[h("span",Ow,le(B(e).runningNodesCount)+"/"+le(B(e).totalNodesCount),1),I[6]||(I[6]=h("span",{class:"count-label"},"节点运行中",-1))]),B(e).recordingDurationText?(X(),K("div",{key:0,class:Ge(["recording-duration",{recording:B(e).isRecording}])},[pe(B($e),{name:"clock",size:"sm"}),h("span",Bw,le(B(e).isRecording?"录制中":"已录制"),1),h("span",kw,le(B(e).recordingDurationText),1)],2)):it("",!0),B(e).hasAnyRunning?(X(),K("div",Vw,[h("span",zw,[pe(B($e),{name:"sensors",size:"sm"}),h("span",Gw,le(B(e).runningRosNodesCount),1),I[7]||(I[7]=h("span",{class:"stat-label"},"ROS节点",-1))]),h("span",Hw,[pe(B($e),{name:"sensors",size:"sm"}),h("span",Ww,le(B(e).activeTopicsCount),1),I[8]||(I[8]=h("span",{class:"stat-label"},"Topics",-1))])])):it("",!0)]),h("div",$w,[h("div",Xw,[h("button",{class:"btn btn-primary",onClick:x,disabled:B(e).hasAnyRunning||B(e).isCommandPending},[pe(B($e),{name:"play",size:"sm"}),I[9]||(I[9]=h("span",{class:"btn-label"},"打开传感器",-1))],8,qw),h("button",{class:"btn btn-danger",onClick:E,disabled:!B(e).hasAnyRunning||B(e).isCommandPending},[pe(B($e),{name:"stop",size:"sm"}),I[10]||(I[10]=h("span",{class:"btn-label"},"关闭传感器",-1))],8,Yw)]),h("div",jw,[h("button",{class:Ge(["btn btn-record",{recording:B(e).isRecording}]),onClick:V,disabled:!B(e).hasAnyRunning||B(e).isRecording||B(e).isCommandPending},[pe(B($e),{name:"record",size:"sm"}),I[11]||(I[11]=h("span",{class:"btn-label"},"开始录制",-1))],10,Kw),h("button",{class:"btn btn-secondary",onClick:D,disabled:!B(e).isRecording||B(e).isCommandPending},[pe(B($e),{name:"stop",size:"sm"}),I[12]||(I[12]=h("span",{class:"btn-label"},"停止录制",-1))],8,Zw)]),h("div",Jw,[h("button",{class:Ge(["btn btn-replay",{replaying:B(e).isReplaying}]),onClick:F,disabled:B(e).hasAnyRunning||B(e).isCommandPending||B(e).bagFiles.length===0},[pe(B($e),{name:"play",size:"sm"}),I[13]||(I[13]=h("span",{class:"btn-label"},"开始回放",-1))],10,Qw),h("button",{class:"btn btn-secondary",onClick:Z,disabled:!B(e).isReplaying||B(e).isCommandPending},[pe(B($e),{name:"stop",size:"sm"}),I[14]||(I[14]=h("span",{class:"btn-label"},"停止回放",-1))],8,eC)]),I[16]||(I[16]=h("div",{class:"spacer"},null,-1)),h("button",{class:"btn btn-warning btn-kill",onClick:ee,disabled:B(e).isCommandPending},[pe(B($e),{name:"alert",size:"sm"}),I[15]||(I[15]=h("span",{class:"btn-label"},"强制停止",-1))],8,tC)]),h("div",nC,[h("div",iC,[h("div",sC,[I[17]||(I[17]=h("h3",null,"ROS计算图",-1)),h("div",rC,[h("button",{class:Ge(["tab-btn",{active:s.value==="nodes"}]),onClick:I[0]||(I[0]=R=>s.value="nodes")}," 节点 ("+le(B(e).rosNodes.length)+") ",3),h("button",{class:Ge(["tab-btn",{active:s.value==="topics"}]),onClick:I[1]||(I[1]=R=>s.value="topics")}," Topics ("+le(B(e).rosTopics.length)+") ",3),h("button",{class:Ge(["tab-btn",{active:s.value==="processes"}]),onClick:I[2]||(I[2]=R=>s.value="processes")}," 进程 ",2)])]),h("div",oC,[s.value==="nodes"?(X(),K("div",aC,[B(e).rosNodes.length===0?(X(),K("div",lC,[h("span",cC,[pe(B($e),{name:"sensors",size:"lg"})]),I[18]||(I[18]=h("span",{class:"empty-text"},"暂无ROS节点",-1)),I[19]||(I[19]=h("span",{class:"empty-hint"},"启动传感器后将自动发现节点",-1))])):(X(),K("div",uC,[(X(!0),K(Ve,null,At(B(e).rosNodes,R=>(X(),K("div",{key:R.name,class:"tree-item"},[h("div",{class:Ge(["tree-header",{expanded:B(e).isNodeExpanded(R.name)}]),onClick:re=>B(e).toggleNodeExpand(R.name)},[h("span",fC,le(B(e).isNodeExpanded(R.name)?"▼":"▶"),1),h("span",hC,[pe(B($e),{name:"sensors",size:"sm"})]),h("span",{class:"tree-name",title:R.name},le(R.name),9,pC),R.publishing.length?(X(),K("span",mC,"Pub:"+le(R.publishing.length),1)):it("",!0),R.subscribing.length?(X(),K("span",gC,"Sub:"+le(R.subscribing.length),1)):it("",!0)],10,dC),B(e).isNodeExpanded(R.name)?(X(),K("div",_C,[R.publishing.length?(X(),K("div",vC,[h("div",xC,[I[20]||(I[20]=h("span",{class:"section-icon"},"Pub",-1)),h("span",null,"发布 ("+le(R.publishing.length)+")",1)]),(X(!0),K(Ve,null,At(R.publishing,(re,Me)=>(X(),K("div",{key:"pub-"+Me,class:"tree-leaf"},[h("span",SC,[pe(B($e),{name:"sensors",size:"sm"})]),h("span",{class:"leaf-name",title:re},le(re),9,MC)]))),128))])):it("",!0),R.subscribing.length?(X(),K("div",yC,[h("div",bC,[I[21]||(I[21]=h("span",{class:"section-icon"},"Sub",-1)),h("span",null,"订阅 ("+le(R.subscribing.length)+")",1)]),(X(!0),K(Ve,null,At(R.subscribing,(re,Me)=>(X(),K("div",{key:"sub-"+Me,class:"tree-leaf"},[h("span",EC,[pe(B($e),{name:"sensors",size:"sm"})]),h("span",{class:"leaf-name",title:re},le(re),9,TC)]))),128))])):it("",!0),R.services.length?(X(),K("div",AC,[h("div",wC,[h("span",CC,[pe(B($e),{name:"settings",size:"sm"})]),h("span",null,"服务 ("+le(R.services.length)+")",1)]),(X(!0),K(Ve,null,At(R.services,(re,Me)=>(X(),K("div",{key:"srv-"+Me,class:"tree-leaf"},[h("span",RC,[pe(B($e),{name:"settings",size:"sm"})]),h("span",{class:"leaf-name",title:re},le(re),9,PC)]))),128))])):it("",!0)])):it("",!0)]))),128))]))])):s.value==="topics"?(X(),K("div",IC,[B(e).rosTopics.length===0?(X(),K("div",LC,[h("span",DC,[pe(B($e),{name:"sensors",size:"lg"})]),I[22]||(I[22]=h("span",{class:"empty-text"},"暂无ROS Topics",-1)),I[23]||(I[23]=h("span",{class:"empty-hint"},"启动传感器后将自动发现Topics",-1))])):(X(),K("div",NC,[(X(!0),K(Ve,null,At(B(e).rosTopics,R=>(X(),K("div",{key:R.name,class:"tree-item"},[h("div",{class:Ge(["tree-header",{expanded:B(e).isTopicExpanded(R.name)}]),onClick:re=>B(e).toggleTopicExpand(R.name)},[h("span",FC,le(B(e).isTopicExpanded(R.name)?"▼":"▶"),1),h("span",OC,[pe(B($e),{name:"sensors",size:"sm"})]),h("span",{class:"tree-name",title:R.name},le(R.name),9,BC),h("span",{class:"tree-type",title:R.type},le(b(R.type)),9,kC)],10,UC),B(e).isTopicExpanded(R.name)?(X(),K("div",VC,[R.publishers.length?(X(),K("div",zC,[h("div",GC,[I[24]||(I[24]=h("span",{class:"section-icon"},"Pub",-1)),h("span",null,"发布者 ("+le(R.publishers.length)+")",1)]),(X(!0),K(Ve,null,At(R.publishers,(re,Me)=>(X(),K("div",{key:"pub-"+Me,class:"tree-leaf"},[I[25]||(I[25]=h("span",{class:"leaf-icon dot-green"},null,-1)),h("span",{class:"leaf-name",title:re},le(re),9,HC)]))),128))])):it("",!0),R.subscribers.length?(X(),K("div",WC,[h("div",$C,[I[26]||(I[26]=h("span",{class:"section-icon"},"Sub",-1)),h("span",null,"订阅者 ("+le(R.subscribers.length)+")",1)]),(X(!0),K(Ve,null,At(R.subscribers,(re,Me)=>(X(),K("div",{key:"sub-"+Me,class:"tree-leaf"},[I[27]||(I[27]=h("span",{class:"leaf-icon dot-blue"},null,-1)),h("span",{class:"leaf-name",title:re},le(re),9,XC)]))),128))])):it("",!0)])):it("",!0)]))),128))]))])):(X(),K("div",qC,[h("div",{class:Ge(["node-item roscore",{running:B(e).roscore.alive}])},[h("div",YC,[pe(B($e),{name:"sensors",size:"md"})]),I[28]||(I[28]=h("div",{class:"node-info"},[h("div",{class:"node-name"},"roscore"),h("div",{class:"node-detail"},"ROS Master")],-1)),h("div",jC,[B(e).roscore.alive?(X(),K("div",KC,[h("span",ZC,"PID: "+le(B(e).roscore.pid),1),h("span",JC,"PGID: "+le(B(e).roscore.pgid),1)])):(X(),K("span",QC,"已停止"))]),h("div",{class:Ge(["node-status",{alive:B(e).roscore.alive}])},le(B(e).roscore.alive?"运行中":"停止"),3)],2),(X(!0),K(Ve,null,At(d.value,R=>{var re;return X(),K("div",{key:R.name,class:Ge(["node-item",{running:R.status==="running"}])},[h("div",eR,[pe(B($e),{name:p(R.name),size:"md"},null,8,["name"])]),h("div",tR,[h("div",nR,le(R.name),1),h("div",iR,le(R.package),1)]),h("div",sR,[(re=R.process)!=null&&re.alive?(X(),K("div",rR,[h("span",oR,"PID: "+le(R.process.pid),1),h("span",aR,"PGID: "+le(R.process.pgid),1)])):(X(),K("span",lR,"已停止"))]),h("div",{class:Ge(["node-status",R.status])},le(g(R.status)),3)],2)}),128)),h("div",{class:Ge(["node-item recorder",{running:B(e).recordProcess.alive}])},[h("div",cR,[pe(B($e),{name:"record",size:"md"})]),I[29]||(I[29]=h("div",{class:"node-info"},[h("div",{class:"node-name"},"kitti_recorder"),h("div",{class:"node-detail"},"数据录制")],-1)),h("div",uR,[B(e).recordProcess.alive?(X(),K("div",dR,[h("span",fR,"PID: "+le(B(e).recordProcess.pid),1),h("span",hR,"PGID: "+le(B(e).recordProcess.pgid),1)])):(X(),K("span",pR,"空闲"))]),h("div",{class:Ge(["node-status",{alive:B(e).recordProcess.alive}])},le(B(e).recordProcess.alive?"录制中":"空闲"),3)],2),h("div",{class:Ge(["node-item replayer",{running:B(e).replayProcess.alive}])},[h("div",mR,[pe(B($e),{name:"play",size:"md"})]),I[30]||(I[30]=h("div",{class:"node-info"},[h("div",{class:"node-name"},"rosbag_play"),h("div",{class:"node-detail"},"数据回放")],-1)),h("div",gR,[B(e).replayProcess.alive?(X(),K("div",_R,[h("span",vR,"PID: "+le(B(e).replayProcess.pid),1),h("span",xR,"PGID: "+le(B(e).replayProcess.pgid),1)])):(X(),K("span",SR,"空闲"))]),h("div",{class:Ge(["node-status",{alive:B(e).replayProcess.alive}])},le(B(e).replayProcess.alive?"回放中":"空闲"),3)],2)]))])]),h("div",MR,[h("div",yR,[h("div",bR,[I[31]||(I[31]=h("h3",null,"录制文件",-1)),h("button",{class:"btn-refresh",onClick:_,disabled:a.value},[pe(B($e),{name:"chevron-down",size:"sm",class:Ge({spin:a.value})},null,8,["class"])],8,ER)]),h("div",TR,[h("div",AR,[bt(h("select",{"onUpdate:modelValue":I[3]||(I[3]=R=>o.value=R),onChange:m,class:"folder-dropdown"},[I[32]||(I[32]=h("option",{value:""},"选择录制时间...",-1)),(X(!0),K(Ve,null,At(B(e).recordingFolders,R=>(X(),K("option",{key:R.name,value:R.name},le(R.created_str)+" - "+le(R.name),9,wR))),128))],544),[[Zr,o.value]])]),h("div",CR,[(X(!0),K(Ve,null,At(B(e).recordingFolders.slice(0,5),R=>(X(),K("div",{key:R.name,class:Ge(["folder-card",{active:o.value===R.name}]),onClick:re=>v(R.name)},[h("span",PR,le(R.created_str),1),h("span",IR,le(R.name),1)],10,RR))),128)),B(e).recordingFolders.length===0?(X(),K("div",LR," 暂无录制文件 ")):it("",!0)]),B(e).folderContents?(X(),K("div",DR,[h("div",NR,[h("span",UR,"总计: "+le(B(e).folderContents.total_size_str),1)]),h("div",FR,[(X(!0),K(Ve,null,At(B(e).folderContents.contents,R=>{var re,Me;return X(),K("div",{key:R.name,class:Ge(["content-item",{rosbag:R.name==="rosbag",active:(re=R.bag_files)==null?void 0:re.some(he=>he.is_active)}])},[h("div",{class:"content-main",onClick:he=>w(R.name)},[h("span",BR,[pe(B($e),{name:R.name==="rosbag"?"record":"folder",size:"sm"},null,8,["name"])]),h("div",kR,[h("span",VR,le(R.name),1),h("span",zR,le(R.size_str),1)]),(Me=R.bag_files)!=null&&Me.some(he=>he.is_active)?(X(),K("span",GR,"● 录制中")):it("",!0),h("span",HR,le(l.value.has(R.name)?"▼":"▶"),1)],8,OR),l.value.has(R.name)&&R.bag_files?(X(),K("div",WR,[(X(!0),K(Ve,null,At(R.bag_files,he=>(X(),K("div",{key:he.name,class:Ge(["bag-file-item",{active:he.is_active,selected:i.value===he.name}]),onClick:ia(He=>L(he.name),["stop"])},[h("span",{class:Ge(["bag-status",{active:he.is_active}])},null,2),h("div",XR,[h("span",qR,le(M(he.name)),1),h("span",YR,le(he.size_str),1)])],10,$R))),128))])):it("",!0)],2)}),128))])])):o.value?(X(),K("div",KR,[pe(B($e),{name:"clock",size:"lg"}),I[34]||(I[34]=h("span",{class:"empty-text"},"加载中...",-1))])):(X(),K("div",jR,[pe(B($e),{name:"folder",size:"lg"}),I[33]||(I[33]=h("span",{class:"empty-text"},"请选择录制文件夹",-1))]))])]),B(e).errorMessage?(X(),K("div",ZR,[h("div",JR,[h("h3",null,[pe(B($e),{name:"alert",size:"sm"}),I[35]||(I[35]=et(" 错误",-1))]),h("button",{class:"btn-close",onClick:I[4]||(I[4]=(...R)=>B(e).clearError&&B(e).clearError(...R))},[pe(B($e),{name:"close",size:"sm"})])]),h("div",QR,[h("p",e2,le(B(e).errorMessage),1)])])):it("",!0),h("details",t2,[h("summary",n2,[I[36]||(I[36]=h("span",null,"操作提示",-1)),pe(B($e),{name:"chevron-down",size:"sm"})]),I[39]||(I[39]=h("div",{class:"panel-header"},[h("h3",null,"使用说明")],-1)),h("div",i2,[I[38]||(I[38]=cr('<div class="help-item" data-v-d5d45af1><span class="help-icon" data-v-d5d45af1>1.</span><span class="help-text" data-v-d5d45af1>点击&quot;打开传感器&quot;启动所有传感器节点</span></div><div class="help-item" data-v-d5d45af1><span class="help-icon" data-v-d5d45af1>2.</span><span class="help-text" data-v-d5d45af1>传感器运行后可点击&quot;开始录制&quot;保存数据</span></div><div class="help-item" data-v-d5d45af1><span class="help-icon" data-v-d5d45af1>3.</span><span class="help-text" data-v-d5d45af1>录制完成后可回放或关闭传感器</span></div>',3)),B(e).isSimulation?(X(),K("div",s2,[pe(B($e),{name:"alert",size:"sm"}),I[37]||(I[37]=h("span",{class:"help-text"},"当前为模拟模式，进程状态为虚拟显示",-1))])):it("",!0)])])])])]))}},o2=Mn(r2,[["__scopeId","data-v-d5d45af1"]]),a2={class:"sequence-studio"},l2={class:"studio-header"},c2={class:"header-brand"},u2={class:"header-sub"},d2={class:"header-actions"},f2={class:"studio-body"},h2={class:"sidebar-search"},p2={class:"sidebar-list"},m2={key:0,class:"sidebar-empty"},g2=["onClick"],_2={class:"seq-item-main"},v2={class:"seq-name"},x2={class:"seq-meta"},S2=["onClick"],M2={class:"workspace-toolbar"},y2={class:"toolbar-info"},b2={class:"toolbar-stat"},E2={class:"toolbar-stat"},T2={class:"toolbar-chips"},A2={class:"sequence-meta"},w2={key:0,class:"workspace-empty"},C2={key:1,class:"timeline-track"},R2=["onClick"],P2={class:"tl-index"},I2={class:"tl-time"},L2=["onUpdate:modelValue"],D2={class:"tl-dots"},N2={key:0,class:"dot car"},U2={key:1,class:"dot gimbal"},F2={key:2,class:"dot lift"},O2=["onClick","disabled"],B2=["onClick","disabled"],k2=["onClick"],V2={class:"workspace-footer"},z2={class:"workspace-empty-large"},G2={class:"inspector-header"},H2={class:"inspector-body"},W2={class:"field-group"},$2={class:"section"},X2={class:"section-head"},q2={class:"field-group"},Y2={class:"field-group"},j2={class:"field-group"},K2={class:"section"},Z2={class:"section-head"},J2={class:"field-group"},Q2={class:"field-group"},e3={class:"field-group"},t3={class:"section"},n3={class:"section-head"},i3={class:"field-group"},s3={key:0,class:"running-bar"},Zl="/api",r3=Sn({__name:"SequenceManageView",setup(t){const e=Er(),n=Ie([]),i=Ie(""),s=Ie(null),r=Ie(""),o=Ie(-1),a=Ie(!1),l=Ie(""),c=Ie("library"),u=Xe(()=>c.value==="library"),f=Xe(()=>c.value==="editor"),d=Xe(()=>{var I;return o.value<0||!((I=s.value)!=null&&I.timeline)?null:s.value.timeline[o.value]}),p=Xe(()=>{if(!l.value)return n.value;const I=l.value.toLowerCase();return n.value.filter(R=>R.name.toLowerCase().includes(I)||R.file.toLowerCase().includes(I))}),g=Xe(()=>{var I,R,re;return(R=(I=s.value)==null?void 0:I.timeline)!=null&&R.length&&((re=s.value.timeline[s.value.timeline.length-1])==null?void 0:re.time)||0}),M=Xe(()=>{var I,R;return(R=(I=s.value)==null?void 0:I.timeline)==null?void 0:R.some(re=>re.car&&re.car.speed>0)}),_=Xe(()=>{var I,R;return(R=(I=s.value)==null?void 0:I.timeline)==null?void 0:R.some(re=>re.gimbal&&(re.gimbal.yaw!==0||re.gimbal.pitch!==0||re.gimbal.roll!==0))}),m=Xe(()=>{var I,R;return(R=(I=s.value)==null?void 0:I.timeline)==null?void 0:R.some(re=>re.lift&&re.lift.height>0)}),v=Xe(()=>{var I,R,re;return((I=s.value)==null?void 0:I.name)&&r.value&&((re=(R=s.value)==null?void 0:R.timeline)==null?void 0:re.length)>0}),w=Xe(()=>{const I=n.value.find(R=>R.file===e.selectedSequenceFile);return(I==null?void 0:I.name)||e.selectedSequenceFile});function b(I){return I&&(I.yaw!==0||I.pitch!==0||I.roll!==0)}async function L(){try{const I=await rs(`${Zl}/sequences`);n.value=await I.json()}catch{}}async function C(I){i.value=I.file,a.value=!1,o.value=-1,c.value="editor";try{const re=await(await rs(`${Zl}/sequence?file=${encodeURIComponent(I.file)}`)).json();s.value={name:re.name||"未命名序列",description:re.description||"",timeline:Array.isArray(re.timeline)?re.timeline.map(Me=>{const he=Me.gimbal||{yaw:0,pitch:0,roll:0},He=Me.lift||{height:0};return he.height!==void 0&&He.height===0&&(He.height=he.height,delete he.height),{time:Me.time||0,car:Me.car||{speed:0,direction:"forward",steering:0},gimbal:he,lift:He}}):[]},r.value=I.file}catch{s.value={name:"加载失败",timeline:[]}}}function T(){i.value="",a.value=!0,r.value=`seq_${Date.now()}.json`,s.value={name:"新序列",timeline:[]},o.value=-1,c.value="editor"}function x(){a.value&&(i.value="",s.value=null,a.value=!1),o.value=-1,c.value="library"}function E(){c.value="library",o.value=-1}function V(I){o.value=o.value===I?-1:I}function D(){if(!s.value)return;const I=s.value.timeline[s.value.timeline.length-1],R=I?I.time+5:0;s.value.timeline.push({time:R,car:{speed:0,direction:"forward",steering:0},gimbal:{yaw:0,pitch:0,roll:0},lift:{height:0}}),F(),o.value=s.value.timeline.length-1}function F(){s.value&&s.value.timeline.sort((I,R)=>I.time-R.time)}function Z(I){s.value&&(s.value.timeline.splice(I,1),o.value>=s.value.timeline.length&&(o.value=s.value.timeline.length-1))}function ee(I,R){if(!s.value)return;const re=I+R;if(re<0||re>=s.value.timeline.length)return;const Me=s.value.timeline[I];s.value.timeline[I]=s.value.timeline[re],s.value.timeline[re]=Me,o.value=re}async function G(){if(s.value){F();try{(await(await rs(`${Zl}/sequences/save`,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({file:r.value,data:s.value})})).json()).success&&(L(),a.value&&(a.value=!1,i.value=r.value))}catch{}}}function q(I){e.setSelectedSequenceFile(I),Nt.send("sequence.run",{file:I})}function k(){Nt.send("sequence.stop")}return us(()=>{L()}),(I,R)=>{var re,Me;return X(),K("div",a2,[h("header",l2,[h("div",c2,[R[15]||(R[15]=h("p",{class:"eyebrow"},"SEQUENCE",-1)),R[16]||(R[16]=h("h1",null,"序列工作室",-1)),h("span",u2,le(n.value.length)+" 个序列",1)]),h("div",d2,[h("button",{class:"btn-create",onClick:T},"+ 新建"),pe(B(St),{variant:"primary",size:"sm",onClick:G,disabled:!v.value},{default:Ye(()=>[...R[17]||(R[17]=[et("保存",-1)])]),_:1},8,["disabled"]),pe(B(St),{variant:"ghost",size:"sm",onClick:x},{default:Ye(()=>[...R[18]||(R[18]=[et("取消",-1)])]),_:1})])]),h("div",f2,[h("aside",{class:Ge(["left-sidebar",{"mobile-hidden":!u.value}])},[h("div",h2,[bt(h("input",{"onUpdate:modelValue":R[0]||(R[0]=he=>l.value=he),type:"text",placeholder:"搜索序列...",class:"search-input"},null,512),[[Wt,l.value]])]),h("div",p2,[p.value.length===0?(X(),K("div",m2,[pe(B($e),{name:"folder",size:"lg"}),R[19]||(R[19]=h("span",null,"暂无序列",-1))])):it("",!0),(X(!0),K(Ve,null,At(p.value,he=>(X(),K("div",{key:he.file,class:Ge(["seq-item",{active:i.value===he.file,running:B(e).sequenceRunning&&B(e).selectedSequenceFile===he.file}]),onClick:He=>C(he)},[h("div",_2,[h("span",v2,le(he.name),1),h("span",x2,le(he.steps)+"步 · "+le(he.duration)+"s",1)]),h("div",{class:"seq-item-actions",onClick:R[1]||(R[1]=ia(()=>{},["stop"]))},[!B(e).sequenceRunning||B(e).selectedSequenceFile!==he.file?(X(),K("button",{key:0,class:"mini-btn run",onClick:He=>q(he.file),title:"运行"},[pe(B($e),{name:"play",size:"sm"})],8,S2)):(X(),K("button",{key:1,class:"mini-btn stop",onClick:k,title:"停止"},[pe(B($e),{name:"stop",size:"sm"})]))])],10,g2))),128))])],2),s.value?(X(),K("section",{key:0,class:Ge(["center-workspace",{"mobile-hidden":!f.value}])},[h("div",M2,[h("button",{class:"mobile-back-btn",onClick:E},"← 序列库"),h("div",y2,[h("span",b2,le(((re=s.value.timeline)==null?void 0:re.length)||0)+" 个关键点",1),h("span",E2,le(g.value)+"s",1)]),h("div",T2,[h("span",{class:Ge(["chip",{on:M.value}])},[pe(B($e),{name:"vehicle",size:"sm"}),R[20]||(R[20]=et(" 车辆",-1))],2),h("span",{class:Ge(["chip",{on:_.value}])},[pe(B($e),{name:"gimbal",size:"sm"}),R[21]||(R[21]=et(" 云台",-1))],2),h("span",{class:Ge(["chip",{on:m.value}])},[pe(B($e),{name:"lift",size:"sm"}),R[22]||(R[22]=et(" 升降",-1))],2)]),h("button",{class:"btn-add",onClick:D},"+ 添加关键点")]),h("div",A2,[bt(h("input",{"onUpdate:modelValue":R[2]||(R[2]=he=>s.value.name=he),type:"text",class:"title-input",placeholder:"序列名称"},null,512),[[Wt,s.value.name]]),bt(h("input",{"onUpdate:modelValue":R[3]||(R[3]=he=>r.value=he),type:"text",class:"filename-input",placeholder:"文件名"},null,512),[[Wt,r.value]])]),(Me=s.value.timeline)!=null&&Me.length?(X(),K("div",C2,[(X(!0),K(Ve,null,At(s.value.timeline,(he,He)=>{var rt,Ke;return X(),K("div",{key:He,class:Ge(["tl-point",{selected:o.value===He}]),onClick:H=>V(He)},[h("span",P2,le(He+1),1),h("div",I2,[bt(h("input",{"onUpdate:modelValue":H=>he.time=H,type:"number",step:"0.1",class:"tl-time-input",onClick:R[4]||(R[4]=ia(()=>{},["stop"])),onChange:F},null,40,L2),[[Wt,he.time,void 0,{number:!0}]]),R[24]||(R[24]=h("span",null,"s",-1))]),h("div",D2,[((rt=he.car)==null?void 0:rt.speed)>0?(X(),K("span",N2)):it("",!0),b(he.gimbal)?(X(),K("span",U2)):it("",!0),((Ke=he.lift)==null?void 0:Ke.height)>0?(X(),K("span",F2)):it("",!0)]),h("div",{class:"tl-controls",onClick:R[5]||(R[5]=ia(()=>{},["stop"]))},[h("button",{class:"ctrl-btn",onClick:H=>ee(He,-1),disabled:He===0},"↑",8,O2),h("button",{class:"ctrl-btn",onClick:H=>ee(He,1),disabled:He===s.value.timeline.length-1},"↓",8,B2),h("button",{class:"ctrl-btn del",onClick:H=>Z(He)},"×",8,k2)])],10,R2)}),128))])):(X(),K("div",w2,[pe(B($e),{name:"plus",size:"lg"}),R[23]||(R[23]=h("span",null,'点击"添加关键点"开始构建序列',-1))])),h("div",V2,[pe(B(St),{variant:"danger",size:"sm",onClick:k,disabled:!B(e).sequenceRunning},{default:Ye(()=>[pe(B($e),{name:"stop",size:"sm"}),R[25]||(R[25]=et(" 停止 ",-1))]),_:1},8,["disabled"]),pe(B(St),{variant:"primary",size:"sm",onClick:G,disabled:!v.value},{default:Ye(()=>[...R[26]||(R[26]=[et("保存",-1)])]),_:1},8,["disabled"])])],2)):(X(),K("section",{key:1,class:Ge(["center-workspace",{"mobile-hidden":!f.value}])},[h("div",z2,[pe(B($e),{name:"sequence",size:"lg"}),R[27]||(R[27]=h("h2",null,"选择或创建序列",-1)),R[28]||(R[28]=h("span",null,"从左侧序列库选择，或点击右上角新建",-1))])],2)),d.value?(X(),K("aside",{key:2,class:Ge(["right-inspector",{"mobile-open":d.value&&f.value}])},[h("div",G2,[h("h3",null,"关键点 #"+le(o.value+1),1),h("button",{class:"close-btn",onClick:R[6]||(R[6]=he=>o.value=-1)},"×")]),h("div",H2,[h("div",W2,[R[29]||(R[29]=h("label",null,"时间 (秒)",-1)),bt(h("input",{"onUpdate:modelValue":R[7]||(R[7]=he=>d.value.time=he),type:"number",step:"0.1",min:"0",class:"field-input",onChange:F},null,544),[[Wt,d.value.time,void 0,{number:!0}]])]),h("div",$2,[h("div",X2,[pe(B($e),{name:"vehicle",size:"sm"}),R[30]||(R[30]=h("span",null,"车辆",-1))]),h("div",q2,[R[31]||(R[31]=h("label",null,"速度 (m/s)",-1)),bt(h("input",{"onUpdate:modelValue":R[8]||(R[8]=he=>d.value.car.speed=he),type:"number",step:"0.1",min:"0",max:"2",class:"field-input"},null,512),[[Wt,d.value.car.speed,void 0,{number:!0}]])]),h("div",Y2,[R[33]||(R[33]=h("label",null,"方向",-1)),bt(h("select",{"onUpdate:modelValue":R[9]||(R[9]=he=>d.value.car.direction=he),class:"field-input"},[...R[32]||(R[32]=[h("option",{value:"forward"},"前进",-1),h("option",{value:"backward"},"后退",-1)])],512),[[Zr,d.value.car.direction]])]),h("div",j2,[R[34]||(R[34]=h("label",null,"转向 (°)",-1)),bt(h("input",{"onUpdate:modelValue":R[10]||(R[10]=he=>d.value.car.steering=he),type:"number",step:"1",min:"-30",max:"30",class:"field-input"},null,512),[[Wt,d.value.car.steering,void 0,{number:!0}]])])]),h("div",K2,[h("div",Z2,[pe(B($e),{name:"gimbal",size:"sm"}),R[35]||(R[35]=h("span",null,"云台",-1))]),h("div",J2,[R[36]||(R[36]=h("label",null,"Yaw (°)",-1)),bt(h("input",{"onUpdate:modelValue":R[11]||(R[11]=he=>d.value.gimbal.yaw=he),type:"number",step:"1",min:"-30",max:"30",class:"field-input"},null,512),[[Wt,d.value.gimbal.yaw,void 0,{number:!0}]])]),h("div",Q2,[R[37]||(R[37]=h("label",null,"Pitch (°)",-1)),bt(h("input",{"onUpdate:modelValue":R[12]||(R[12]=he=>d.value.gimbal.pitch=he),type:"number",step:"1",min:"-30",max:"30",class:"field-input"},null,512),[[Wt,d.value.gimbal.pitch,void 0,{number:!0}]])]),h("div",e3,[R[38]||(R[38]=h("label",null,"Roll (°)",-1)),bt(h("input",{"onUpdate:modelValue":R[13]||(R[13]=he=>d.value.gimbal.roll=he),type:"number",step:"1",min:"-30",max:"30",class:"field-input"},null,512),[[Wt,d.value.gimbal.roll,void 0,{number:!0}]])])]),h("div",t3,[h("div",n3,[pe(B($e),{name:"lift",size:"sm"}),R[39]||(R[39]=h("span",null,"升降",-1))]),h("div",i3,[R[40]||(R[40]=h("label",null,"高度 (mm)",-1)),bt(h("input",{"onUpdate:modelValue":R[14]||(R[14]=he=>d.value.lift.height=he),type:"number",step:"10",min:"0",max:"1000",class:"field-input"},null,512),[[Wt,d.value.lift.height,void 0,{number:!0}]])])])])],2)):it("",!0)]),B(e).sequenceRunning?(X(),K("div",s3,[R[41]||(R[41]=h("span",{class:"running-dot"},null,-1)),h("span",null,"序列执行中: "+le(w.value),1),h("button",{class:"btn-stop-mini",onClick:k},"停止")])):it("",!0)])}}});const o3=Mn(r3,[["__scopeId","data-v-4b8746cf"]]),a3={class:"logs-view"},l3={class:"page-heading"},c3={class:"heading-actions"},u3={class:"filter-toolbar"},d3=["value"],f3={class:"checkbox-option"},h3={class:"checkbox-option"},p3={class:"logs-layout"},m3={class:"file-sidebar"},g3={class:"file-list-body"},_3={key:0,class:"empty-state"},v3={key:1,class:"file-tree"},x3=["onClick"],S3={class:"toggle-icon"},M3={class:"date-label"},y3={class:"date-count"},b3={class:"date-files"},E3=["onClick"],T3={class:"file-info"},A3={class:"file-name"},w3={class:"file-meta"},C3={key:0,class:"status-dot error"},R3={key:1,class:"status-dot warn"},P3={class:"content-area"},I3={key:0,class:"empty-viewer"},L3={key:1,class:"empty-viewer"},D3={key:2,class:"empty-viewer"},N3={key:3,class:"log-content"},U3={class:"line-num"},F3={key:0,class:"line-time"},O3={key:1,class:"line-level"},B3=["innerHTML"],k3={key:0,class:"load-more"},V3={class:"content-footer"},z3={class:"footer-stats"},G3={key:0},H3={class:"stat-error"},W3={class:"stat-warn"},$3=Sn({__name:"LogsView",setup(t){const e={filters:"logs_view_filters",expandedDates:"logs_view_expanded",lastFile:"logs_view_last_file"};function n(){try{const H=JSON.parse(localStorage.getItem(e.filters)||"{}"),N=JSON.parse(localStorage.getItem(e.expandedDates)||"{}"),z=localStorage.getItem(e.lastFile);return{filters:H,expanded:N,lastFile:z}}catch{return{filters:{},expanded:{},lastFile:null}}}function i(){try{localStorage.setItem(e.filters,JSON.stringify({date:r.value,module:o.value,type:a.value})),localStorage.setItem(e.expandedDates,JSON.stringify(d.value)),p.value&&localStorage.setItem(e.lastFile,p.value.path)}catch{}}const s=n(),r=Ie(s.filters.date||""),o=Ie(s.filters.module||""),a=Ie(s.filters.type||""),l=Ie(""),c=Ie(!1),u=Ie(!0),f=Ie([]),d=Ie(s.expanded||{}),p=Ie(null),g=Ie([]),M=Ie(200),_=Ie(!1),m=Ie(null),v=Xe(()=>{const H=new Set(f.value.map(N=>N.date));return Array.from(H).sort().reverse()}),w=Xe(()=>f.value.filter(H=>!(r.value&&H.date!==r.value||o.value&&H.module!==o.value||a.value&&H.type!==a.value))),b=Xe(()=>{const H={};return w.value.forEach(N=>{H[N.date]||(H[N.date]=[]),H[N.date].push(N)}),Object.entries(H).sort(([N],[z])=>z.localeCompare(N)).map(([N,z])=>({date:N,files:z.sort((Q,xe)=>xe.mtime-Q.mtime)}))}),L=Xe(()=>[...g.value].reverse().map((N,z)=>({...N,displayNumber:g.value.length-z})).slice(0,M.value)),C=Xe(()=>M.value<g.value.length),T=Xe(()=>g.value.filter(H=>H.level==="ERROR").length),x=Xe(()=>g.value.filter(H=>H.level==="WARN").length);async function E(){try{const N=await(await rs("/api/logs")).json();if(f.value=N.map(z=>{const Q=z.path.split("/");return{...z,date:Q[Q.length-3]||"unknown",module:Q[Q.length-2]||"unknown",type:V(Q[Q.length-1]||""),displayName:Q[Q.length-1]||"",hasError:!1,hasWarn:!1}}),s.lastFile){const z=f.value.find(Q=>Q.path===s.lastFile);z&&(d.value[z.date]=!0)}Object.keys(d.value).length===0&&b.value.length>0&&(d.value[b.value[0].date]=!0)}catch{}}function V(H){return H.includes("app")?"app":H.includes("state")?"state":H.includes("sensor")?"sensor":H.includes("can")?"can":"other"}function D(H){return{app:"terminal",state:"dashboard",sensor:"sensors",can:"settings",other:"folder"}[H]||"folder"}function F(H){d.value[H]=!d.value[H],i()}async function Z(H){p.value=H,M.value=200,g.value=[],_.value=!0,i();try{const z=await(await rs(`/api/logs/${H.path}?lines=5000`)).json(),Q=(z.content||[]).length;g.value=(z.content||[]).map((xe,be)=>{const Je=G(xe,be+1);return Je.originalNumber=be+1,Je.displayNumber=Q-be,Je})}catch{g.value=[{number:1,text:"Error: Failed to load log file",level:"ERROR"}]}finally{_.value=!1}}async function ee(){p.value&&await Z(p.value)}function G(H,N){const z={number:N,text:H,timestamp:"",level:"",original:H},Q=H.match(/^(\d{2}:\d{2}:\d{2})/);Q&&(z.timestamp=Q[1]);const xe=H.match(/\b(ERROR|WARN|INFO|DEBUG)\b/);return xe&&(z.level=xe[1]),z.text=H.replace(/^\d{2}:\d{2}:\d{2}\s*/,"").replace(/\[\d{8}_\d+\.\w+\]\s*/,"").replace(/\b(ERROR|WARN|INFO|DEBUG)\b\s*/,"").trim(),z}function q(H){var N;return((N=H.level)==null?void 0:N.toLowerCase())||""}function k(H){if(!H)return"";let N=I(H);N=N.replace(/\[([A-Z_]+)\]/g,'<span class="log-module">[$1]</span>'),N=N.replace(/(-?\d+\.?\d*)/g,'<span class="log-number">$1</span>');const z={ARRIVED:"log-status-arrived",MOVING:"log-status-moving",IDLE:"log-status-idle",UP:"log-status-up",DOWN:"log-status-down",STOP:"log-status-stop",FWD:"log-status-fwd",REV:"log-status-rev",ON:"log-status-on",OFF:"log-status-off"};for(const[Q,xe]of Object.entries(z))N=N.replace(new RegExp(`\\b${Q}\\b`,"g"),`<span class="${xe}">${Q}</span>`);return N}function I(H){const N=document.createElement("div");return N.textContent=H,N.innerHTML}function R(H){return l.value?H.original.toLowerCase().includes(l.value.toLowerCase()):!1}function re(){if(!l.value||!g.value.length)return;const H=g.value.findIndex(N=>N.original.toLowerCase().includes(l.value.toLowerCase()));H>=0&&(H>=M.value&&(M.value=H+50),Ps(()=>{var z;const N=(z=m.value)==null?void 0:z.querySelector(`.log-line:nth-child(${H+1})`);N==null||N.scrollIntoView({behavior:"smooth",block:"center"})}))}function Me(){M.value+=200}function he(){if(!p.value||!g.value.length)return;const H=g.value.map(xe=>xe.original).join(`
`),N=new Blob([H],{type:"text/plain"}),z=URL.createObjectURL(N),Q=document.createElement("a");Q.href=z,Q.download=p.value.name,Q.click(),URL.revokeObjectURL(z)}function He(){r.value="",o.value="",a.value="",l.value="",i()}function rt(H){if(!H||H==="unknown")return"未知日期";const N=H.replace(/-/g,"");return N.length===8?`${N.slice(0,4)}-${N.slice(4,6)}-${N.slice(6,8)}`:H}function Ke(H){return H<1024?H+" B":H<1024*1024?(H/1024).toFixed(1)+" KB":(H/(1024*1024)).toFixed(1)+" MB"}return zn([r,o,a],()=>{r.value&&(d.value[r.value]=!0),i()}),us(()=>{E()}),(H,N)=>(X(),K("div",a3,[h("header",l3,[N[9]||(N[9]=h("div",null,[h("p",{class:"eyebrow"},"LOGS"),h("h1",null,"日志浏览器")],-1)),h("div",c3,[pe(B(St),{variant:"secondary",size:"sm",onClick:E},{default:Ye(()=>[...N[6]||(N[6]=[et("刷新",-1)])]),_:1}),pe(B(St),{variant:"secondary",size:"sm",onClick:ee,disabled:!p.value},{default:Ye(()=>[...N[7]||(N[7]=[et("Flush",-1)])]),_:1},8,["disabled"]),pe(B(St),{variant:"secondary",size:"sm",onClick:he,disabled:!p.value},{default:Ye(()=>[...N[8]||(N[8]=[et("下载",-1)])]),_:1},8,["disabled"])])]),h("div",u3,[bt(h("select",{"onUpdate:modelValue":N[0]||(N[0]=z=>r.value=z),class:"filter-select"},[N[10]||(N[10]=h("option",{value:""},"全部日期",-1)),(X(!0),K(Ve,null,At(v.value,z=>(X(),K("option",{key:z,value:z},le(rt(z)),9,d3))),128))],512),[[Zr,r.value]]),bt(h("select",{"onUpdate:modelValue":N[1]||(N[1]=z=>o.value=z),class:"filter-select"},[...N[11]||(N[11]=[cr('<option value="" data-v-8f60e11d>全部模块</option><option value="backend" data-v-8f60e11d>后端</option><option value="chassis" data-v-8f60e11d>底盘</option><option value="damiao" data-v-8f60e11d>云台</option><option value="hardware" data-v-8f60e11d>硬件</option><option value="lift" data-v-8f60e11d>升降</option><option value="orchestrator" data-v-8f60e11d>序列</option><option value="can" data-v-8f60e11d>CAN</option>',8)])],512),[[Zr,o.value]]),bt(h("select",{"onUpdate:modelValue":N[2]||(N[2]=z=>a.value=z),class:"filter-select"},[...N[12]||(N[12]=[cr('<option value="" data-v-8f60e11d>全部类型</option><option value="app" data-v-8f60e11d>应用日志</option><option value="state" data-v-8f60e11d>状态日志</option><option value="sensor" data-v-8f60e11d>传感器</option><option value="can" data-v-8f60e11d>CAN</option>',5)])],512),[[Zr,a.value]]),bt(h("input",{"onUpdate:modelValue":N[3]||(N[3]=z=>l.value=z),type:"text",placeholder:"搜索日志...",class:"search-input",onKeyup:Ov(re,["enter"])},null,544),[[Wt,l.value]]),h("button",{class:"btn-search",onClick:re},"搜索"),N[15]||(N[15]=h("div",{class:"spacer"},null,-1)),h("label",f3,[bt(h("input",{type:"checkbox","onUpdate:modelValue":N[4]||(N[4]=z=>c.value=z)},null,512),[[fc,c.value]]),N[13]||(N[13]=et(" 自动滚动 ",-1))]),h("label",h3,[bt(h("input",{type:"checkbox","onUpdate:modelValue":N[5]||(N[5]=z=>u.value=z)},null,512),[[fc,u.value]]),N[14]||(N[14]=et(" 时间戳 ",-1))])]),h("div",p3,[h("aside",m3,[h("div",g3,[w.value.length===0?(X(),K("div",_3,"无匹配文件")):(X(),K("div",v3,[(X(!0),K(Ve,null,At(b.value,z=>(X(),K("div",{key:z.date,class:"date-group"},[h("div",{class:"date-header",onClick:Q=>F(z.date)},[h("span",S3,le(d.value[z.date]?"▼":"▶"),1),h("span",M3,le(rt(z.date)),1),h("span",y3,"("+le(z.files.length)+")",1)],8,x3),bt(h("div",b3,[(X(!0),K(Ve,null,At(z.files,Q=>{var xe;return X(),K("div",{key:Q.path,class:Ge(["file-item",{active:((xe=p.value)==null?void 0:xe.path)===Q.path}]),onClick:be=>Z(Q)},[h("div",{class:Ge(["file-icon","icon-"+Q.type])},[pe(B($e),{name:D(Q.type),size:"sm"},null,8,["name"])],2),h("div",T3,[h("span",A3,le(Q.displayName),1),h("span",w3,le(Q.module)+" · "+le(Ke(Q.size)),1)]),Q.hasError?(X(),K("span",C3)):Q.hasWarn?(X(),K("span",R3)):it("",!0)],10,E3)}),128))],512),[[uv,d.value[z.date]]])]))),128))]))])]),h("section",P3,[h("div",{class:"log-viewer",ref_key:"logViewer",ref:m},[p.value?_.value?(X(),K("div",L3,[...N[17]||(N[17]=[h("span",null,"加载中...",-1)])])):g.value.length===0?(X(),K("div",D3,[...N[18]||(N[18]=[h("span",null,"日志文件为空",-1)])])):(X(),K("div",N3,[(X(!0),K(Ve,null,At(L.value,(z,Q)=>(X(),K("div",{key:Q,class:Ge(["log-line",[q(z),{highlight:R(z)}]])},[h("span",U3,"#"+le(z.displayNumber||z.number),1),u.value&&z.timestamp?(X(),K("span",F3,le(z.timestamp),1)):it("",!0),z.level?(X(),K("span",O3,le(z.level),1)):it("",!0),h("span",{class:"line-text",innerHTML:k(z.text)},null,8,B3)],2))),128)),C.value?(X(),K("div",k3,[h("button",{class:"btn-load-more",onClick:Me},"加载更多 ("+le(g.value.length-L.value.length)+" 行)",1)])):it("",!0)])):(X(),K("div",I3,[pe(B($e),{name:"terminal",size:"lg"}),N[16]||(N[16]=h("span",null,"选择左侧日志文件查看",-1))]))],512),h("div",V3,[h("div",z3,[p.value?(X(),K("span",G3,"共 "+le(g.value.length)+" 行 | "+le(L.value.length)+" 显示",1)):it("",!0),h("span",H3,"错误: "+le(T.value),1),h("span",W3,"警告: "+le(x.value),1)]),h("button",{class:"btn-clear-filters",onClick:He},"清除筛选")])])])]))}});const X3=Mn($3,[["__scopeId","data-v-8f60e11d"]]),bh=5e3,Eh=4e3,q3=Wa("logStream",()=>{const t=Ie([]),e=Ie(!1),n=Ie(!1),i=Ie(!0),s=Ie(0),r=Ie(Date.now()),o=Xe(()=>t.value.length),a=Xe(()=>t.value.length>0);function l(v){if(n.value){s.value++;return}t.value.unshift(v),t.value.length>bh&&(t.value=t.value.slice(0,Eh))}function c(v){if(v.length!==0){if(n.value){s.value+=v.length;return}t.value.unshift(...v),t.value.length>bh&&(t.value=t.value.slice(0,Eh))}}function u(){t.value=[],s.value=0}function f(v){e.value=v}function d(v){n.value=v,v||(s.value=0)}function p(){d(!n.value)}function g(v){i.value=v}function M(v){s.value=v}function _(){r.value=Date.now()}function m(){t.value=[],e.value=!1,n.value=!1,i.value=!0,s.value=0}return{logs:t,isConnected:e,isPaused:n,autoScroll:i,pendingCount:s,lastVisitTime:r,logCount:o,hasLogs:a,addLog:l,addLogs:c,clearLogs:u,setConnected:f,setPaused:d,togglePause:p,setAutoScroll:g,setPendingCount:M,updateLastVisitTime:_,reset:m}}),Y3={class:"log-stream-view"},j3={class:"page-heading"},K3={class:"heading-actions"},Z3={class:"toolbar"},J3={class:"checkbox-option"},Q3={key:0,class:"empty-state"},eP=["innerHTML"],tP={class:"status-bar"},nP={key:0,class:"pending-badge"},iP=1e3,sP=3e4,rP=Sn({__name:"LogStreamView",setup(t){const e=q3(),n=Ie(null);let i=null,s=null,r=null,o=0,a=!1;const l={"\x1B[0m":"</span>","\x1B[m":"</span>","\x1B[30m":'<span class="ansi-black">',"\x1B[31m":'<span class="ansi-red">',"\x1B[32m":'<span class="ansi-green">',"\x1B[33m":'<span class="ansi-yellow">',"\x1B[34m":'<span class="ansi-blue">',"\x1B[35m":'<span class="ansi-magenta">',"\x1B[36m":'<span class="ansi-cyan">',"\x1B[37m":'<span class="ansi-white">',"\x1B[90m":'<span class="ansi-bright-black">',"\x1B[91m":'<span class="ansi-bright-red">',"\x1B[92m":'<span class="ansi-bright-green">',"\x1B[93m":'<span class="ansi-bright-yellow">',"\x1B[94m":'<span class="ansi-bright-blue">',"\x1B[95m":'<span class="ansi-bright-magenta">',"\x1B[96m":'<span class="ansi-bright-cyan">',"\x1B[97m":'<span class="ansi-bright-white">',"\x1B[1m":'<span class="ansi-bold">',"\x1B[2m":'<span class="ansi-dim">'};function c(_){if(!_)return"";let m=_.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");for(const[b,L]of Object.entries(l))m=m.split(b).join(L);const v=(m.match(/<span class="ansi-/g)||[]).length,w=(m.match(/<\/span>/g)||[]).length;for(let b=0;b<v-w;b++)m+="</span>";return m}function u(){e.autoScroll&&n.value&&(n.value.scrollTop=0)}function f(){if((i==null?void 0:i.readyState)===WebSocket.OPEN||(i==null?void 0:i.readyState)===WebSocket.CONNECTING)return;r&&(clearInterval(r),r=null),a=!1;const m=`${window.location.protocol==="https:"?"wss:":"ws:"}//${window.location.host}/ws/logs`;i=new WebSocket(m),i.onopen=()=>{e.setConnected(!0),e.setPendingCount(0),o=0,r=setInterval(()=>{(i==null?void 0:i.readyState)===WebSocket.OPEN&&i.send("ping")},3e4)},i.onmessage=v=>{v.data!=="pong"&&(e.addLog(v.data),Ps(()=>u()))},i.onclose=()=>{if(e.setConnected(!1),r&&(clearInterval(r),r=null),a)return;const v=Math.min(iP*2**o,sP);o+=1,s&&clearTimeout(s),s=setTimeout(()=>{e.isConnected||f()},v)},i.onerror=()=>{}}function d(){a=!0,r&&(clearInterval(r),r=null),s&&(clearTimeout(s),s=null),o=0,i&&(i.close(),i=null)}function p(){d(),e.clearLogs(),f()}function g(){e.clearLogs()}function M(){e.togglePause()}return zn(()=>e.isPaused,_=>{!_&&e.pendingCount>0&&(e.setPendingCount(0),Ps(()=>u()))}),us(()=>{e.updateLastVisitTime(),f()}),Ns(()=>{d()}),(_,m)=>(X(),K("div",Y3,[h("header",j3,[m[3]||(m[3]=h("div",null,[h("p",{class:"eyebrow"},"STREAM"),h("h1",null,"实时日志")],-1)),h("div",K3,[pe(B(ho),{variant:B(e).isConnected?"success":"danger",dot:""},{default:Ye(()=>[et(le(B(e).isConnected?"已连接":"断开"),1)]),_:1},8,["variant"]),pe(B(St),{variant:"secondary",size:"sm",onClick:g},{default:Ye(()=>[...m[1]||(m[1]=[et("清空",-1)])]),_:1}),pe(B(St),{variant:"secondary",size:"sm",onClick:M},{default:Ye(()=>[et(le(B(e).isPaused?"继续":"暂停"),1)]),_:1}),pe(B(St),{variant:"primary",size:"sm",onClick:p,disabled:B(e).isConnected},{default:Ye(()=>[...m[2]||(m[2]=[et("重连",-1)])]),_:1},8,["disabled"])])]),h("div",Z3,[h("label",J3,[bt(h("input",{type:"checkbox","onUpdate:modelValue":m[0]||(m[0]=v=>B(e).autoScroll=v)},null,512),[[fc,B(e).autoScroll]]),m[4]||(m[4]=et(" 自动滚动 ",-1))]),m[5]||(m[5]=h("div",{class:"spacer"},null,-1))]),h("div",{class:"log-container",ref_key:"logContainer",ref:n},[B(e).logs.length===0?(X(),K("div",Q3,[pe(B($e),{name:"terminal",size:"lg"}),m[6]||(m[6]=h("span",null,"等待日志输出...",-1))])):it("",!0),(X(!0),K(Ve,null,At(B(e).logs,(v,w)=>(X(),K("div",{key:w,class:"log-line",innerHTML:c(v)},null,8,eP))),128))],512),h("div",tP,[h("span",null,"行数: "+le(B(e).logCount),1),B(e).pendingCount>0?(X(),K("span",nP,"待处理: "+le(B(e).pendingCount),1)):it("",!0)])]))}});const oP=Mn(rP,[["__scopeId","data-v-3083a5f7"]]),aP=[{path:"/",name:"dashboard",component:MS,meta:{title:"总览",shortTitle:"总览",icon:"dashboard"}},{path:"/gimbal",name:"gimbal",component:IA,meta:{title:"云台控制",shortTitle:"云台",icon:"gimbal"}},{path:"/lift",name:"lift",component:nw,meta:{title:"升降控制",shortTitle:"升降",icon:"lift"}},{path:"/chassis",name:"chassis",component:Iw,meta:{title:"底盘控制",shortTitle:"底盘",icon:"chassis"}},{path:"/sensors",name:"sensors",component:o2,meta:{title:"传感器",shortTitle:"传感器",icon:"sensors"}},{path:"/sequence",name:"sequence",component:o3,meta:{title:"序列管理",shortTitle:"序列",icon:"sequence"}},{path:"/logs",name:"logs",component:X3,meta:{title:"日志浏览",shortTitle:"日志",icon:"logs"}},{path:"/log-stream",name:"log-stream",component:oP,meta:{title:"实时日志",shortTitle:"终端",icon:"terminal"}}],uu=px({history:X0(),routes:aP,scrollBehavior(){return{top:0}}}),lP={class:"toast-container"},cP={class:"toast-icon"},uP={class:"toast-content"},dP={class:"toast-title"},fP={key:0,class:"toast-message"},hP=["onClick"],pP=Sn({__name:"ToastContainer",setup(t){const e=jm(),n={success:"✓",error:"✕",warning:"⚠",info:"ℹ"};return(i,s)=>(X(),Ai(lp,{to:"body"},[h("div",lP,[pe(Cv,{name:"toast"},{default:Ye(()=>[(X(!0),K(Ve,null,At(B(e).activeToasts,r=>(X(),K("div",{key:r.id,class:Ge(["toast",r.type])},[h("div",cP,le(n[r.type]),1),h("div",uP,[h("div",dP,le(r.title),1),r.message?(X(),K("div",fP,le(r.message),1)):it("",!0)]),h("button",{class:"toast-close",onClick:o=>B(e).remove(r.id)},[...s[0]||(s[0]=[h("svg",{viewBox:"0 0 24 24",fill:"none",stroke:"currentColor","stroke-width":"2"},[h("line",{x1:"18",y1:"6",x2:"6",y2:"18"}),h("line",{x1:"6",y1:"6",x2:"18",y2:"18"})],-1)])],8,hP)],2))),128))]),_:1})])]))}});const mP=Mn(pP,[["__scopeId","data-v-97d60789"]]),gP={class:"top-bar"},_P={class:"top-bar-inner"},vP={key:0,class:"top-nav","aria-label":"Primary"},xP={key:1,class:"page-title-mobile"},SP={class:"top-actions"},MP={class:"main-content"},yP={key:0,class:"status-bar"},bP={class:"status-bar-inner"},EP={class:"status-group"},TP={class:"status-item"},AP={class:"status-item"},wP={class:"battery-bar"},CP={class:"status-value"},RP={class:"status-item"},PP={class:"status-value"},IP={class:"status-item"},LP={class:"mini-bar"},DP={class:"status-value"},NP={class:"status-item"},UP={class:"mini-bar"},FP={class:"status-value"},OP={class:"status-item"},BP={class:"status-value font-mono"},kP={key:1,class:"status-bar-mobile"},VP={class:"status-compact"},zP={class:"battery-compact"},GP={class:"expand-hint"},HP={key:0,class:"status-expanded"},WP={class:"status-row"},$P={class:"status-row"},XP={class:"font-mono"},qP={class:"status-row"},YP={key:0,class:"mobile-drawer"},jP={class:"drawer-header"},KP={class:"drawer-content"},ZP=Sn({__name:"App",setup(t){const e=Er(),n=tm(),i=uu.getRoutes().filter(T=>{var x;return(x=T.meta)==null?void 0:x.title}),s=Ie(!1),r=Ie(!1),o=Ie(!1),a=Ie("-"),l=Ie("");let c=null;const u={status:T=>e.updateState(T),connected:()=>e.setConnected(!0),disconnected:()=>e.setConnected(!1),emergency_stop:()=>e.addLog("急停已触发","warn")},f=Xe(()=>{var x;const T=i.find(E=>E.path===uu.currentRoute.value.path);return String(((x=T==null?void 0:T.meta)==null?void 0:x.title)||"SimpleCar")}),d=Xe(()=>n.systemResources);function p(){s.value=window.innerWidth<=768}function g(){r.value=!r.value}function M(){o.value=!o.value}function _(){o.value=!1}function m(T){return Math.max(0,Math.min(100,Number.isFinite(T)?T:0))}function v(T,x=0){return(Number.isFinite(T)?T:0).toFixed(x)}async function w(){try{const T=await rs("/api/network");if(T.ok){const x=await T.json();a.value=x.tailscale_ip||x.primary_ip||window.location.hostname;return}}catch{}a.value=window.location.hostname}async function b(){const T=await r0();Nt.setAuthRequired(T.required),T.required&&!$a()&&em()}function L(){const T=new Date;l.value=T.toLocaleString("zh-CN",{month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit"})}function C(){Nt.send("emergency_stop")||e.addLog("急停命令发送失败：WebSocket 未连接","error")}return us(async()=>{p(),window.addEventListener("resize",p),await b(),w(),L(),c=setInterval(L,1e3),Object.entries(u).forEach(([T,x])=>{Nt.on(T,x)}),Nt.connect()}),Ns(()=>{window.removeEventListener("resize",p),c&&clearInterval(c),Object.entries(u).forEach(([T,x])=>{Nt.off(T,x)}),Nt.disconnect()}),(T,x)=>{const E=sc("router-link"),V=sc("router-view");return X(),K("div",{class:Ge(["app",{"is-mobile":s.value}])},[h("header",gP,[h("div",_P,[pe(E,{to:"/",class:"brand",onClick:_},{default:Ye(()=>[...x[0]||(x[0]=[h("span",{class:"brand-text"},"SimpleCar",-1)])]),_:1}),s.value?(X(),K("div",xP,le(f.value),1)):(X(),K("nav",vP,[(X(!0),K(Ve,null,At(B(i),D=>(X(),Ai(E,{key:D.path,to:D.path,class:Ge(["nav-item",{active:T.$route.path===D.path}])},{default:Ye(()=>[pe(B($e),{name:String(D.meta.icon),size:"sm"},null,8,["name"]),h("span",null,le(D.meta.shortTitle||D.meta.title),1)]),_:2},1032,["to","class"]))),128))])),h("div",SP,[s.value?(X(),K("button",{key:0,class:Ge(["icon-button",{active:o.value}]),onClick:M},[pe(B($e),{name:"menu"})],2)):it("",!0),h("button",{class:"btn-emergency",onClick:C},[pe(B($e),{name:"stop",size:"sm"}),x[1]||(x[1]=h("span",{class:"btn-text"},"急停",-1))])])])]),h("main",MP,[pe(V,null,{default:Ye(({Component:D})=>[pe(ll,{name:"page",mode:"out-in"},{default:Ye(()=>[(X(),Ai(g_(D)))]),_:2},1024)]),_:1})]),s.value?(X(),K("footer",kP,[h("div",{class:"status-bar-mobile-inner",onClick:g},[h("div",VP,[h("span",{class:Ge(["status-dot",{connected:B(e).connected}])},null,2),h("span",zP,le(v(B(e).chassis.battery_soc,0))+"%",1),h("span",GP,le(r.value?"收起":"详情"),1)]),r.value?(X(),K("div",HP,[h("div",WP,[x[9]||(x[9]=h("span",null,"电压",-1)),h("span",null,le(v(B(e).chassis.battery_voltage,1))+"V",1)]),h("div",$P,[x[10]||(x[10]=h("span",null,"IP",-1)),h("span",XP,le(a.value),1)]),h("div",qP,[x[11]||(x[11]=h("span",null,"时间",-1)),h("span",null,le(l.value),1)])])):it("",!0)])])):(X(),K("footer",yP,[h("div",bP,[h("div",EP,[h("div",TP,[h("span",{class:Ge(["status-dot",{connected:B(e).connected}])},null,2),h("span",null,le(B(e).connected?"已连接":"未连接"),1)]),x[7]||(x[7]=h("span",{class:"status-sep"},"·",-1)),h("div",AP,[x[2]||(x[2]=h("span",null,"电池",-1)),h("div",wP,[h("div",{class:"battery-fill",style:Ci({width:m(B(e).chassis.battery_soc)+"%"})},null,4)]),h("span",CP,le(v(B(e).chassis.battery_soc,0))+"%",1)]),x[8]||(x[8]=h("span",{class:"status-sep"},"·",-1)),h("div",RP,[h("span",PP,le(v(B(e).chassis.battery_voltage,1))+"V",1)]),d.value?(X(),K(Ve,{key:0},[x[5]||(x[5]=h("span",{class:"status-sep"},"·",-1)),h("div",IP,[x[3]||(x[3]=h("span",null,"CPU",-1)),h("div",LP,[h("div",{class:"mini-fill",style:Ci({width:m(d.value.cpu_percent)+"%"})},null,4)]),h("span",DP,le(v(d.value.cpu_percent,0))+"%",1)]),x[6]||(x[6]=h("span",{class:"status-sep"},"·",-1)),h("div",NP,[x[4]||(x[4]=h("span",null,"内存",-1)),h("div",UP,[h("div",{class:"mini-fill",style:Ci({width:m(d.value.memory_percent)+"%"})},null,4)]),h("span",FP,le(v(d.value.memory_used_gb,1))+"G",1)])],64)):it("",!0)]),h("div",OP,[h("span",BP,le(l.value),1)])])])),(X(),Ai(lp,{to:"body"},[pe(ll,{name:"fade"},{default:Ye(()=>[s.value&&o.value?(X(),K("div",{key:0,class:"menu-overlay",onClick:_})):it("",!0)]),_:1}),pe(ll,{name:"slide"},{default:Ye(()=>[s.value&&o.value?(X(),K("nav",YP,[h("div",jP,[x[12]||(x[12]=h("span",{class:"drawer-title"},"SimpleCar",-1)),h("button",{class:"drawer-close",onClick:_},[pe(B($e),{name:"close"})])]),h("div",KP,[(X(!0),K(Ve,null,At(B(i),D=>(X(),Ai(E,{key:D.path,to:D.path,class:Ge(["drawer-item",{active:T.$route.path===D.path}]),onClick:_},{default:Ye(()=>[pe(B($e),{name:String(D.meta.icon)},null,8,["name"]),h("span",null,le(D.meta.title),1)]),_:2},1032,["to","class"]))),128))])])):it("",!0)]),_:1})])),pe(mP)],2)}}});const Yu=Vv(ZP),Km=Wv();Km.use(n0);Yu.use(Km);Yu.use(uu);Yu.mount("#app");
