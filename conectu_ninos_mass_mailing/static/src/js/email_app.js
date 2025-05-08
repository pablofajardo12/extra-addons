// static/src/js/messages.js
odoo.define('portal_messages', function (require) {
    'use strict';

    const publicWidget = require('web.public.widget');
    const ajax = require('web.ajax');

    publicWidget.registry.MessagePreview = publicWidget.Widget.extend({
        selector: '.email-app',
        events: {
            'click .email-item': '_onClickMessage',
            'click .send-btn': '_onSendReply',
            'click #btn-action-reply': '_handleReplyBox',
            'click .email-view-header': '_hideEmailView',
            'click #sent-emails': '_fetchSentEmails',
            'click #received-emails': '_fetchReceivedEmails',
        },

        // Mensaje actualmente seleccionado
        currentMessageId: null,
        replyBox: null,

        init: function () {
            this._super.apply(this, arguments);
            this.loadingStates = {
                messages: false,
                currentMessage: false,
                attachments: false,
                reply: false
            };
        },

        _showLoader: function ($container) {
            const loaderHtml = `
                <div class="loader-container text-center py-4">
                    <i class="fa fa-spinner fa-spin fa-2x"></i>
                    <div class="loader-text mt-2">Cargando...</div>
                </div>
            `;
            $container.html(loaderHtml);
        },

        async _fetchMessages(inbox) {
            var $inbox = $('.email-items');
            this._showLoader($inbox);

            try {
                const messages = await this._rpc({
                    route: `/my/messages`,
                    params: { inbox }
                });
                return messages;
            } catch (error) {
                console.error('Error in _fetchMessages:', error);
                return null;
            }
        },

        _fetchReceivedEmails: async function (ev) {
            ev?.preventDefault();
            const messages = await this._fetchMessages('inbox');

            const $inbox = $('.email-items');
            const html = this._renderMessages(messages);
            $inbox.html(html);
        },

        _fetchSentEmails: async function (ev) {
            ev?.preventDefault();
            const messages = await this._fetchMessages('sent');

            const $inbox = $('.email-items');
            const html = this._renderMessages(messages);
            $inbox.html(html);
        },

        _renderMessagesTableHeader: function () {
            return `
                <div class="email-table-header">
                <div class="header-cell sender-cell">Remitente</div>
                <div class="header-cell content-cell">Asunto</div>
                <div class="header-cell time-cell">Fecha</div>
                </div>
            `;
        },

        _renderMessages(messages) {
            if (!messages) {
                console.warn('Messages is undefined or null');
                return this._renderNoMessages();
            }

            if (!Array.isArray(messages)) {
                console.warn('Messages is not an array:', messages);
                return this._renderNoMessages();
            }

            if (messages.length === 0) {
                return this._renderNoMessages();
            }

            const header = this._renderMessagesTableHeader();

            const messagesHtml = messages.map(message => {
                if (!message) return '';

                const subject = this._getMessageSubject(message);

                return `
                    <div class="email-item unread" data-message-id="${message.id || ''}">
                        <div class="sender">${_.escape(message.author || '')}</div>
                        <div class="content">
                            <div class="subject">${_.escape(subject || '')}</div>
                            <div class="preview">${_.escape(message.body_preview || '')}</div>
                        </div>
                        <div class="time">${_.escape(message.date || '')}</div>
                    </div>
                `;
            }).join('');

            return header + messagesHtml;
        },

        _renderNoMessages: function () {
            return `
                <div class="no-messages-container text-center py-4">
                    <div class="no-messages-icon mb-3">
                        <i class="fa fa-envelope-o fa-3x text-muted"></i>
                    </div>
                    <div class="no-messages-text text-muted">
                        No hay mensajes para mostrar
                    </div>
                </div>
            `;
        },

        _getMessageSubject: function (message) {
            if (!message) return '';

            if (message.model === 'children.massive.message') {
                return `Notificación masiva${message.subject ? ': ' + message.subject : ''}`;
            }

            if (message.res_id) {
                return message.record_name || message.subject || '';
            }

            return message.subject || '';
        },

        async start() {
            await this._super(...arguments);
            return this._initializeMessages();
        },

        async _initializeMessages() {
            const $inbox = $('.email-items');

            try {
                $inbox.html(this._getLoaderHtml());

                const messages = await this._fetchMessages('inbox');

                if (!messages) {
                    console.warn("No messages received from server");
                    $inbox.html(this._renderNoMessages());
                    return;
                }

                const html = this._renderMessages(messages);
                $inbox.html(html);

            } catch (error) {
                console.error('Error initializing messages:', error);
                $inbox.html(this._getErrorHtml('Error al cargar los mensajes'));
            }
        },

        _hideEmailView: function (ev) {
            ev.preventDefault();
            document.querySelector('.email-view').classList.remove('show');
        },

        _onClickMessage: function (ev) {
            ev.preventDefault();
            const $item = $(ev.currentTarget);
            const messageId = $item.data('message-id');

            if (!messageId) return;

            this.currentMessageId = messageId;

            this._removeReplyBox(); // Limpiar al cambiar mensaje
            this._loadMessage(messageId);
        },

        _fetchAttachments: function (messageId) {
            return this._rpc({
                route: `/my/messages/${messageId}/attachments`

            });
        },


        _renderAttachment: function (attachment) {
            const isImage = attachment.mimetype && attachment.mimetype.startsWith('image/');
            const url = attachment.url;  // Usar la URL del JSON

            // if (isImage) {
            //     return `
            //         <div class="attachment image-attachment">
            //             <a href="${url}" target="_blank" data-toggle="lightbox">
            //                 <img src="${url}" 
            //                      alt="${attachment.name}" 
            //                      class="img-fluid preview-image"
            //                      data-zoomable
            //                      style="max-width: 200px; max-height: 200px;">
            //             </a>
            //             <div class="attachment-name">${_.escape(attachment.name)}</div>
            //         </div>`;
            // }

            return `
                <div class="attachment">
                    <a href="${url}" 
                       download="${_.escape(attachment.name)}"
                       class="btn btn-link">
                        <i class="fa fa-download"></i> ${_.escape(attachment.name)}
                    </a>
                </div>`;
        },

        _loadMessage: async function (messageId) {
            const $preview = $('.email-view');
            this._showLoader($preview);

            try {
                // Load message data
                const messageData = await this._rpc({
                    route: '/my/messages/message/' + messageId
                });

                if (messageData.error) {
                    $preview.html(this._getErrorHtml(messageData.error));
                    return;
                }

                // Render base message content
                $preview.html(this._renderMessage(messageData));

                // Show loader for attachments in a separate container
                const $attachmentsContainer = $('<div class="attachments-container"></div>');
                $preview.append($attachmentsContainer);
                this._showLoader($attachmentsContainer);

                // Load and render attachments
                const attachments = await this._fetchAttachments(messageId);
                if (attachments.length > 0) {
                    const attachmentsHtml = `
                        <div class="attachments">
                            <h6>Adjuntos (${attachments.length})</h6>
                            ${attachments.map(attachment => this._renderAttachment(attachment)).join('')}
                        </div>
                    `;
                    $attachmentsContainer.html(attachmentsHtml);
                } else {
                    $attachmentsContainer.remove();
                }

                this._handleInternalLinks();
                $preview.addClass('show');

                // Add reply box if message can be replied to
                if (messageData.can_reply) {
                    const $replyBox = $(this.renderReplyBox());
                    $preview.append($replyBox);
                }
            } catch (error) {
                console.error('Error loading message:', error);
                $preview.html(this._getErrorHtml('Error al cargar el mensaje'));
            }
        },

        _handleReplyBox: function (ev) {
            ev.preventDefault();

            if (this.replyBox) {
                this._removeReplyBox();
            } else {
                this.replyBox = $(this.renderReplyBox());
                $('.email-view').append(this.replyBox);
                this._focusReplyInput();
            }
        },

        _removeReplyBox: function () {
            if (this.replyBox) {
                this.replyBox.remove();
                this.replyBox = null;
            }
        },

        _focusReplyInput: function () {
            setTimeout(() => {
                this.$('#reply-input').focus();
            }, 100);
        },


        _getLoaderHtml: function () {
            return `
                <div class="text-center py-4">
                    <i class="fa fa-spinner fa-spin fa-2x"></i>
                </div>
            `;
        },

        _getErrorHtml: function (error) {
            return `
                <div class="alert alert-danger">
                    ${error}
                </div>
            `;
        },

        _renderMessage: function (data) {
            return `
            ${this.renderEmailHeader(data)}
            ${this.renderEmailInfo(data)}
            ${this.renderEmailBody(data)}
            `;
        },

        renderEmailHeader: function (data) {
            const name = data.model == 'children.massive.message' ?
                `Notifiación masiva${data.subject ? ':' + data.subject : ''}` : data.subject || data.record_name;

            return `
           <div class="email-view-header">
                <h1>${name}</h1>
                <div class="email-actions">
                <!--
                    <button class="action-btn" id="btn-action-reply">↩️ Responder</button>
                    <button class="action-btn">⭐ Destacar</button>
                    <button class="action-btn">🗑️ Eliminar</button>-->
                </div>
            </div>
            `;
        },

        renderEmailInfo: function (data) {
            return `
             <div class="email-info">
                <img
                    src="${data.author_image}"
                    alt="Avatar del Remitente"
                    class="rounded-circle me-3 sender-avatar" />
                <div class="details">
                    <div class="name">${data.author} <span class="email">
                        &lt;${data.email_from}&gt;</span></div>
                    <div class="date">${data.date}</div>
                </div>
            </div>
            `;
        },

        renderEmailBody: function (data) {
            return `
             <div class="email-body">
                ${data.body}
            </div>
            `;
        },

        renderReplyBox: function () {
            return `
             <div class="reply-box">
                <textarea id="reply-input" placeholder="Escribe tu respuesta aquí..."></textarea>
                <div class="reply-actions">
                    <button class="send-btn">Enviar</button>
                </div>
            </div>
            `;
        },

        _renderAuthorSection: function (data) {
            return `
                <div class="d-flex align-items-center">
                    <img src="${data.author_image}" 
                         class="rounded-circle me-3"
                         width="60"
                         height="60"/>
                    <div>
                        <h2>${data.subject}</h2>
                        <div class="d-flex align-items-center">
                            <h5 class="mb-0">${data.author}</h5>
                            <small class="text-muted ms-2">${data.email_from}</small>
                        </div>
                        <small class="text-muted">${data.date}</small>
                    </div>
                </div>
            `;
        },

        _handleInternalLinks: function () {
            $('#message_preview_content a').each(function () {
                if (this.href.startsWith(window.location.origin)) {
                    $(this).on('click', function (e) {
                        e.preventDefault();
                        window.location.href = this.href;
                    });
                }
            });
        },

        _onSendReply: async function (ev) {
            if (!this.currentMessageId) {
                this._showToast('error', 'Selecciona un mensaje primero');
                return;
            }

            const $replyInput = this.$('#reply-input');
            const reply = $replyInput.val().trim();

            if (!reply) {
                this._showToast('warning', 'Escribe una respuesta');
                return;
            }

            const $replyBox = this.$('.reply-box');
            this._showLoader($replyBox);

            try {
                const data = await this._rpc({
                    route: '/my/messages/reply',
                    params: {
                        message_id: this.currentMessageId,
                        body: reply
                    }
                });

                if (data.error) {
                    this._showToast('error', data.error);
                    return;
                }

                this._showToast('success', 'Respuesta enviada');
                $replyInput.val('');
                this._removeReplyBox();
            } catch (error) {
                console.error('Error sending reply:', error);
                this._showToast('error', 'Error al enviar la respuesta');
            }
        },

        // Helper para notificaciones (sin cambiar estilos)
        _showToast: function (type, message) {
            const Toast = Swal.mixin({
                toast: true,
                position: "top-end",
                showConfirmButton: false,
                timer: 3000,
                timerProgressBar: true,
                didOpen: (toast) => {
                    toast.onmouseenter = Swal.stopTimer;
                    toast.onmouseleave = Swal.resumeTimer;
                }
            });

            Toast.fire({
                icon: type,
                title: message
            });
        },
    });

    return {
        MessagePreview: publicWidget.registry.MessagePreview
    };
});