
import json
from django.http import JsonResponse,StreamingHttpResponse
from .models import Conversation,Message
from orders.models import Order
from django.shortcuts import get_object_or_404
from support.agents import run_support_agent
from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from.event_queue import subscribe,unsubscribe,publish



def chat(request, order_id):
    if request.method == "POST":
        data = json.loads(request.body)
        user_message = data.get("message", "").strip()

        if not user_message:
            return JsonResponse(
                {"error": "Empty message"},
                status=400
            )
        order=get_object_or_404(Order, id=order_id, user=request.user)
        conversation, created = Conversation.objects.get_or_create(user=request.user, order=order)

        # event={'type':"user_message","message":user_message,"name":request.user.first_name}

        # publish(conversation.id,event)
        
        Message.objects.create(conversation=conversation,role="user",content=user_message)
        #send user message into converstaion Lmm
        reply=run_support_agent(user_message,conversation.id,order.id, request.user.id)
        #store the LMM reply
        Message.objects.create(conversation=conversation,role="assistant",content=reply)


        
        return JsonResponse({
            "reply": reply
        })

@staff_member_required
def dashboard(request):
    conversation=Conversation.objects.all().order_by("-created_at")
    context={
        "conversation":conversation
    }
    return render(request,"dashboard.html",context)

@staff_member_required
def conversation_detailview(request,conversation_id):
    conversation=get_object_or_404(Conversation,id=conversation_id)
    messages=conversation.messages.order_by("created_at")
    agentlogs=conversation.agentlogs.order_by("created_at")
    context={
        "converstaion":conversation,
        "messages":messages,
        "agentlogs":agentlogs
    }
    return render(request,"conv_detailview.html",context)
@staff_member_required
def coversation_stream(request,conversation_id):
    def event_strem(conversation_id):
        q=subscribe(conversation_id)
        try:
            while True:
                event =q .get()#wait for the next event
                yield f"data:{json.dumps(event)}\n\n"
        finally:
            unsubscribe(conversation_id,q)



    return StreamingHttpResponse(event_strem(conversation_id),content_type="text/event-stream")
